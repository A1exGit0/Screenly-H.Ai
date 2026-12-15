#pragma once
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

// Preserve fine strokes: use the neighbourhood mean as a reference, not a replacement.
static void sharpen(uint8_t *pixels, size_t width, size_t height) {
    if (width < 3 || height < 3) return;
    uint8_t *original = malloc(width * height);
    if (!original) return;
    memcpy(original, pixels, width * height);
    for (size_t y=1; y+1<height; y++) {
        for (size_t x=1; x+1<width; x++) {
            size_t i=y*width+x;
            int sum=0;
            for (size_t row=i-width; row<=i+width; row+=width)
                sum += original[row-1]+original[row]+original[row+1];
            int delta = original[i] - (sum+4)/9;
            if (abs(delta)<6) continue;
            int v = original[i] + delta/2;
            pixels[i] = v<0 ? 0 : v>255 ? 255 : v;
        }
    }
    free(original);
}
