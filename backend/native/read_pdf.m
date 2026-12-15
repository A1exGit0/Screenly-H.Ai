#import <PDFKit/PDFKit.h>
#import <Vision/Vision.h>
#import <sys/resource.h>

#include "scan.h"
#include "visual.h"

static CGContextRef render(PDFPage *page, CGFloat target, CGAffineTransform *matrix) {
    NSRect r = [page boundsForBox:kPDFDisplayBoxCropBox];
    if (!isfinite(r.size.width) || !isfinite(r.size.height) ||
        r.size.width < 1 || r.size.height < 1 || MAX(r.size.width,r.size.height)>10000) return NULL;
    CGPDFPageRef pdf = page.pageRef;
    if (!pdf) return NULL;
    BOOL sideways = CGPDFPageGetRotationAngle(pdf) % 180 != 0;
    CGFloat scale = target / MAX(r.size.width,r.size.height);
    size_t w = MAX(1, lround((sideways ? r.size.height : r.size.width)*scale));
    size_t h = MAX(1, lround((sideways ? r.size.width : r.size.height)*scale));
    CGColorSpaceRef gray = CGColorSpaceCreateDeviceGray();
    CGContextRef ctx = CGBitmapContextCreate(NULL,w,h,8,w,gray,kCGImageAlphaNone);
    CGColorSpaceRelease(gray);
    if (!ctx) return NULL;
    CGRect box = CGRectMake(0,0,w,h);
    CGContextSetGrayFillColor(ctx,1,1);
    CGContextFillRect(ctx,box);
    CGContextSetInterpolationQuality(ctx,kCGInterpolationHigh);
    *matrix=CGPDFPageGetDrawingTransform(pdf,kCGPDFCropBox,box,0,true);
    CGContextConcatCTM(ctx,*matrix);
    CGContextDrawPDFPage(ctx,pdf);
    return ctx;
}

static CGImageRef prepareScan(PDFPage *page, BOOL boost) {
    CGAffineTransform matrix;
    CGFloat points=MAX([page boundsForBox:kPDFDisplayBoxCropBox].size.width,[page boundsForBox:kPDFDisplayBoxCropBox].size.height);
    CGContextRef ctx=render(page,boost ? 2800 : MIN(2800,MAX(1600,points*2.5)),&matrix);
    if (!ctx) return NULL;
    size_t w=CGBitmapContextGetWidth(ctx), h=CGBitmapContextGetHeight(ctx);
    uint8_t *pixels=CGBitmapContextGetData(ctx);
    if (boost) for (size_t i=0;i<w*h;i++) pixels[i]=MAX(0,255-4*(255-pixels[i]));
    sharpen(pixels,w,h);
    CGImageRef image = CGBitmapContextCreateImage(ctx);
    CGContextRelease(ctx);
    return image;
}

static NSString *recognize(PDFPage *page, BOOL boost) {
    CGImageRef image = prepareScan(page,boost);
    if (!image) return nil;
    VNRecognizeTextRequest *request = [VNRecognizeTextRequest new];
    request.recognitionLevel = VNRequestTextRecognitionLevelAccurate;
    request.recognitionLanguages = @[@"de-DE",@"en-US"];
    VNImageRequestHandler *handler = [[VNImageRequestHandler alloc] initWithCGImage:image options:@{}];
    CGImageRelease(image);
    if (![handler performRequests:@[request] error:nil]) return nil;
    NSMutableArray *lines = [NSMutableArray array];
    for (VNRecognizedTextObservation *observation in request.results) {
        NSString *text = [observation topCandidates:1].firstObject.string;
        if (text) [lines addObject:text];
    }
    return [lines componentsJoinedByString:@"\n"];
}

int main(int argc, const char **argv) {
    @autoreleasepool {
        struct rlimit cpu = {35,35};
        setrlimit(RLIMIT_CPU,&cpu);
        NSData *bytes = [[NSFileHandle fileHandleWithStandardInput] readDataToEndOfFile];
        PDFDocument *doc = [[PDFDocument alloc] initWithData:bytes];
        if (!doc || doc.isEncrypted || !doc.pageCount || doc.pageCount>12) return 2;
        NSMutableArray *pages = [NSMutableArray array];
        NSUInteger total = 0;
        for (NSUInteger i=0; i<doc.pageCount; i++) @autoreleasepool {
            PDFPage *page = [doc pageAtIndex:i];
            NSString *text = page.string;
            BOOL force=argc>1 && strcmp(argv[1],"ocr")==0;
            BOOL off=argc>1 && strcmp(argv[1],"off")==0;
            BOOL empty=![text stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet].length;
            if ((off && empty) || text.length>40000) return 3;
            NSMutableDictionary *result=[NSMutableDictionary dictionary];
            if (!empty) {
                CGAffineTransform matrix;
                CGContextRef ctx=render(page,1440,&matrix);
                if (ctx) {
                    NSDictionary *check=inspectLines(page,ctx,matrix);
                    CGContextRelease(ctx);
                    result[@"visual"]=check;
                    if (!off && !force && ([check[@"faint"] integerValue] || text.length<30)) {
                        NSString *second=recognize(page,[check[@"faint"] integerValue]>0);
                        result[@"comparison"]=second.length<=40000 ? (second ?: @"") : @"";
                    }
                }
            }
            if (force || empty) text=recognize(page,NO);
            if (!text.length || (total+=text.length)>40000) return 3;
            result[@"text"]=text;
            result[@"ocr"]=[NSNumber numberWithBool:(force || empty)];
            [pages addObject:result];
        }
        NSData *output = [NSJSONSerialization dataWithJSONObject:pages options:0 error:nil];
        if (!output) return 4;
        [[NSFileHandle fileHandleWithStandardOutput] writeData:output];
    }
    return 0;
}
