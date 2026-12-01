// VC Demo: an original GBA scene used for screenshots. Public domain.
typedef unsigned short u16; typedef unsigned char u8; typedef volatile u16 vu16;
#define REG(a) (*(vu16*)(0x4000000+(a)))
#define VRAM ((vu16*)0x6000000)
static int mix(int a,int b,int t,int m){return a+(b-a)*t/m;}
static u16 rgb(int r,int g,int b){return (r>>3)|((g>>3)<<5)|((b>>3)<<10);}
static const signed char wave[16]={0,2,3,4,4,4,3,2,0,-2,-3,-4,-4,-4,-3,-2};
// 5x7 letters for the title
static const char* const L[]={"01110,10000,10000,01110,00001,00001,11110","10001,10001,10001,10001,10001,10001,01110","10001,11001,10101,10011,10001,10001,10001","11110,10000,10000,11110,10000,10000,11110","11111,00100,00100,00100,00100,00100,00100","01110,10001,10001,11111,10001,10001,10001","11111,00100,00100,00100,00100,00100,11111","10000,10000,10000,10000,10000,10000,11111"};
static void px(int x,int y,u16 c){if(x>=0&&x<240&&y>=0&&y<160)VRAM[y*240+x]=c;}
static void box(int x,int y,int w,int h,u16 c){for(int j=0;j<h;j++)for(int i=0;i<w;i++)px(x+i,y+j,c);}
static void word(const u8*s,int n,int x,int y,int z){for(int p=0;p<3;p++)for(int k=0;k<n;k++){const char*g=L[s[k]];for(int r=0;r<7;r++)for(int c=0;c<5;c++)if(g[r*6+c]=='1'){int X=x+(k*6+c)*z,Y=y+r*z;if(p==0)box(X-1,Y-1,z+2,z+4,rgb(90,24,72));else if(p==1)box(X,Y+1,z,z,rgb(200,80,40));else box(X,Y,z,z,r<3?rgb(255,248,210):rgb(255,206,90));}}}
static u16 sky(int x,int y){int dx=x-166,dy=y-66,d=dx*dx+dy*dy;if(d<26*26)return rgb(255,mix(246,190,y-40>0?y-40:0,52),mix(190,90,y-40>0?y-40:0,52));
 int r=mix(74,255,y,92),g=mix(52,150,y,92),b=mix(140,92,y,92);if(d<46*46){r=mix(r,255,1,3);g=mix(g,210,1,3);}return rgb(r,g,b);}
static u16 scene(int x,int y,int t){
 if(y<92){int m1=58+((x*7/5)%70>35?70-(x*7/5)%70:(x*7/5)%70)*-1/2+24; int m2=74+(((x+30)%96)>48?96-((x+30)%96):((x+30)%96))*-2/5+10;
  if(y>m2+6&&y>70)return rgb(58,36,86); if(y>m1+8)return rgb(112,60,112);
  return sky(x,y);}
 int d=y-92;int w=wave[((x>>1)+(y*3)+t)&15];int r=mix(236,30,d,68),g=mix(132,44,d,68),b=mix(104,104,d,68);
 int s=x-166;if(s<0)s=-s;if(s<24+w*2-d/5+6&&((y+(t>>2))&3)<2)return rgb(255,214,120);
 if(((x+w*3+t)&31)<9&&((y*5+(x>>4))&7)==0)return rgb(r+26>255?255:r+26,g+26,b+34);
 return rgb(r,g,b);}
static void boat(int x,int y){for(int i=0;i<30;i++){int h=i<15?i:29-i;(void)h;box(x+i,y,1,i<3||i>26?4:8-(i<6||i>23?2:0),rgb(120,46,36));}box(x,y,30,2,rgb(240,220,190));box(x+14,y-34,2,34,rgb(70,36,40));
 for(int j=0;j<30;j++){box(x+17,y-33+j,j*13/30+1,1,j%10<2?rgb(230,90,60):rgb(255,250,236));int k=j*10/30;box(x+13-k,y-31+j,k+1,1,rgb(250,232,200));}}
int main(void){REG(0)=0x403;static const u8 a[]={0,1,2,0,3,4},c[]={0,5,6,7};
 int bx=40;unsigned f=0;for(int y=0;y<160;y++)for(int x=0;x<240;x++)VRAM[y*240+x]=scene(x,y,0);
 word(a,6,16,12,3);word(c,4,16,38,3);
 for(;;){while(REG(6)>=160);while(REG(6)<160);f++;
  if((f&7)==0){for(int y=92;y<160;y++)for(int x=0;x<240;x++)VRAM[y*240+x]=scene(x,y,f>>2);boat(bx,104);}
 }}
