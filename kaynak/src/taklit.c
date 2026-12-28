// Yalnızca test için: /dev/vboxuser taklidi (çekirdeğin denetim kurallarıyla)
#define _GNU_SOURCE
#include <dlfcn.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <unistd.h>
#include <time.h>
#include <linux/vboxguest.h>
static int F=-1,gc=0,fm=0; static char son[64]="";
static int ac(const char*p){ if(strcmp(p,"/dev/vboxuser"))return -1; static int(*o)(const char*,int,...); if(!o)o=dlsym(RTLD_NEXT,"open"); return F=o("/dev/null",O_RDWR|O_CLOEXEC); }
#define W(n) int n(const char*p,int f,...){int r=ac(p); if(r>=0)return r; va_list a;va_start(a,f);int m=va_arg(a,int);va_end(a); static int(*o)(const char*,int,...); if(!o)o=dlsym(RTLD_NEXT,#n); return o(p,f,m);}
W(open) W(open64)
static void oku(char*b){ FILE*f=fopen("/tmp/boyut","r"); b[0]=0; if(f){ if(!fgets(b,64,f))b[0]=0; fclose(f);} }
#define CHK(i,o) if(h->size_in!=24+(i)||h->size_out!=24+(o)){errno=EINVAL;return -1;}
int ioctl(int fd,unsigned long rq,...){ va_list a;va_start(a,rq);void*p=va_arg(a,void*);va_end(a); static int(*o)(int,unsigned long,...); if(!o)o=dlsym(RTLD_NEXT,"ioctl"); if(fd!=F||F<0)return o(fd,rq,p);
 rq&=0xffffffff; struct vbg_ioctl_hdr*h=p; unsigned sz=h->size_in>h->size_out?h->size_in:h->size_out; if(h->version!=0x10001||_IOC_SIZE(rq)!=sz){errno=EINVAL;return -1;} unsigned*d=(unsigned*)(h+1);
 if(rq==VBG_IOCTL_CHANGE_FILTER_MASK){CHK(8,0) fm=d[0];h->rc=0;return 0;}
 if(rq==VBG_IOCTL_ACQUIRE_GUEST_CAPABILITIES){CHK(12,0) gc=d[1];h->rc=0;return 0;}
 if(rq==VBG_IOCTL_WAIT_FOR_EVENTS){CHK(8,4) if(!(fm&d[1])||!(gc&4)){errno=EINVAL;return -1;} for(unsigned t=0;t<d[0];t+=200){char b[64];oku(b);if(strcmp(b,son)){strcpy(son,b);d[0]=4;h->rc=0;return 0;} usleep(200000);} errno=ETIMEDOUT;return -1;}
 if(_IOC_NR(rq)==2){ if(h->size_in!=h->size_out||h->type!=81||sz<60){errno=EINVAL;return -1;} int w=0,H=0; sscanf(son,"%dx%d",&w,&H); d[1]=1; d[6]=w; d[7]=H; h->rc=0; return 0;}
 errno=ENOTTY; return -1; }
