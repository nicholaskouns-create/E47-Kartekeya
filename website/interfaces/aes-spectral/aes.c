#include <stdint.h>
#include <stdio.h>
#include <string.h>
static uint8_t s[256], inv[256];
static uint8_t mul(uint8_t a,uint8_t b){uint8_t p=0;while(b){if(b&1)p^=a;a=(uint8_t)((a<<1)^((a&128)?0x11b:0));b>>=1;}return p;}
static void init(void){for(int x=0;x<256;x++){uint8_t b=1;for(int i=0;i<254;i++)b=mul(b,x);uint8_t y=0x63;for(int i=0;i<5;i++)y^=(uint8_t)((b<<i)|(b>>(8-i)));s[x]=y;inv[y]=x;}}
static void keyexp(const uint8_t*k,uint8_t*w){memcpy(w,k,16);uint8_t r=1,t[4];for(int i=16;i<176;i+=4){memcpy(t,w+i-4,4);if(i%16==0){uint8_t a=t[0];t[0]=s[t[1]]^r;t[1]=s[t[2]];t[2]=s[t[3]];t[3]=s[a];r=mul(r,2);}for(int j=0;j<4;j++)w[i+j]=w[i+j-16]^t[j];}}
static void add(uint8_t*a,const uint8_t*k){for(int i=0;i<16;i++)a[i]^=k[i];}
static void shift(uint8_t*a,int d){uint8_t t[16];memcpy(t,a,16);for(int c=0;c<4;c++)for(int r=0;r<4;r++)a[4*c+r]=t[4*((c+d*r+16)%4)+r];}
static void mix(uint8_t*a,int inverse){uint8_t f[4]={2,3,1,1},g[4]={14,11,13,9};uint8_t *m=inverse?g:f;for(int c=0;c<4;c++){uint8_t t[4];memcpy(t,a+4*c,4);for(int r=0;r<4;r++){a[4*c+r]=0;for(int j=0;j<4;j++)a[4*c+r]^=mul(t[j],m[(j-r+4)%4]);}}}
static void encrypt(uint8_t*a,const uint8_t*w){add(a,w);for(int r=1;r<=10;r++){for(int i=0;i<16;i++)a[i]=s[a[i]];shift(a,1);if(r<10)mix(a,0);add(a,w+16*r);}}
static void decrypt(uint8_t*a,const uint8_t*w){add(a,w+160);for(int r=9;r>=0;r--){shift(a,-1);for(int i=0;i<16;i++)a[i]=inv[a[i]];add(a,w+16*r);if(r)mix(a,1);}}
int main(void){uint8_t k[16]={0x2b,0x7e,0x15,0x16,0x28,0xae,0xd2,0xa6,0xab,0xf7,0x15,0x88,0x09,0xcf,0x4f,0x3c},p[16]={0x32,0x43,0xf6,0xa8,0x88,0x5a,0x30,0x8d,0x31,0x31,0x98,0xa2,0xe0,0x37,0x07,0x34},e[16]={0x39,0x25,0x84,0x1d,0x02,0xdc,0x09,0xfb,0xdc,0x11,0x85,0x97,0x19,0x6a,0x0b,0x32},a[16],w[176];init();keyexp(k,w);memcpy(a,p,16);encrypt(a,w);for(int i=0;i<16;i++)printf("%02x",a[i]);puts("");if(memcmp(a,e,16))return 1;decrypt(a,w);if(memcmp(a,p,16))return 2;puts("AES-128 known answer and inverse PASS");return 0;}
