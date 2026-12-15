// Measure rendered text regions independently of the PDF's font colour metadata.
static NSDictionary *inspectLines(PDFPage *page, CGContextRef ctx, CGAffineTransform matrix) {
    NSString *source = page.string;
    size_t width = CGBitmapContextGetWidth(ctx), height = CGBitmapContextGetHeight(ctx);
    const uint8_t *pixels = CGBitmapContextGetData(ctx);
    NSUInteger checked=0, faint=0, skipped=0, line=0, budget=4000000;
    NSDictionary *sample=nil;
    for (NSUInteger start=0; start<source.length;) {
        NSUInteger end, contents;
        [source getLineStart:NULL end:&end contentsEnd:&contents forRange:NSMakeRange(start,0)];
        NSRange range=NSMakeRange(start,contents-start);
        start=end;
        line++;
        if (range.length<4) continue;
        if (line>250 || !budget) { skipped++; continue; }
        PDFSelection *selection=[page selectionForRange:range];
        CGRect r=CGRectIntersection(CGRectApplyAffineTransform([selection boundsForPage:page],matrix),
                                    CGRectMake(0,0,width,height));
        if (CGRectIsNull(r) || !isfinite(r.size.width) || !isfinite(r.size.height) ||
            r.size.width<8 || r.size.height<3) { skipped++; continue; }
        size_t x=floor(r.origin.x), y=floor(height-CGRectGetMaxY(r));
        size_t w=floor(r.size.width), h=floor(r.size.height);
        if (x>=width || y>=height || w>width-x || h>height-y || w*h>budget) { skipped++; continue; }
        budget-=w*h;
        checked++;
        int lo=255,hi=0;
        for (size_t j=0;j<h;j++) for (size_t k=0;k<w;k++) {
            int v=pixels[(y+j)*width+x+k];
            lo=MIN(lo,v); hi=MAX(hi,v);
        }
        if (hi-lo>=55) continue;
        faint++;
        if (sample || w>1000 || h>72 || w*h>32000) continue;
        NSMutableData *strip=[NSMutableData dataWithLength:w*h];
        for (size_t j=0;j<h;j++) memcpy((uint8_t*)strip.mutableBytes+j*w,pixels+(y+j)*width+x,w);
        sample=@{@"line":@(line),@"width":@(w),@"height":@(h),@"min":@(lo),@"max":@(hi),
                 @"pixels":[strip base64EncodedStringWithOptions:0]};
    }
    return @{@"checked":@(checked),@"faint":@(faint),@"skipped":@(skipped),@"sample":sample ?: NSNull.null};
}
