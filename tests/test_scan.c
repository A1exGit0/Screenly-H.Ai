#include "../backend/native/scan.h"
#include <assert.h>

int main(void) {
    uint8_t sample[] = {200,200,200,200,100,200,200,200,200};
    sharpen(sample,3,3);
    assert(sample[4]==56 && sample[0]==200);
    uint8_t flat[25];
    memset(flat,120,sizeof flat);
    flat[12]=122;
    sharpen(flat,5,5);
    assert(flat[12]==122 && flat[6]==120);
    sample[4]=0;
    sharpen(sample,3,3);
    assert(sample[4]==0);
}
