/* Portable Linux double-click launcher; resolve the adjacent code directory. */
#include <unistd.h>
#include <limits.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    char binary[PATH_MAX], script[PATH_MAX];
    ssize_t n=readlink("/proc/self/exe",binary,sizeof(binary)-1);
    if(n<0)return 1;
    binary[n]=0;
    char *slash=strrchr(binary,'/');
    if(!slash)return 1;
    *slash=0;
#ifdef PLAY_GAME
    const char *entry="play.py";
#else
    const char *entry="play.py";
#endif
    if(snprintf(script,sizeof(script),"%s/code/installer/%s",binary,entry)>=(int)sizeof(script))return 1;
    if(argc>1 && strcmp(argv[1],"--check")==0){puts(script);return access(script,R_OK)==0?0:1;}
    execlp("python3","python3",script,(char*)0);
    execlp("zenity","zenity","--error","--text=Python 3 is missing. Install Python 3 and Tkinter to open the installer.",(char*)0);
    perror("Python 3 required");return 1;
}
