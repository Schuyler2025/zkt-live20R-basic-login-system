#include <stdio.h>
#include <dlfcn.h>
#include <string.h>
#include <stdlib.h>
#include <signal.h>
#include <unistd.h>
#include <sys/time.h>
#include <time.h>
#include <sys/sysinfo.h>
#include "include/zkinterface.h"
#include "include/libzkfperrdef.h"
#include "include/libzkfptype.h"
#include "include/libzkfp.h"
#include "include/tool.h"

#define LogDebug (printf("[%d][%s]",__LINE__,__FILE__),printf)


#ifndef HANDLE
#define HANDLE void *
#endif

#define ENROLLCNT 3
HANDLE m_libHandle = NULL;
HANDLE m_hDevice = NULL;
HANDLE m_hDBCache = NULL;
unsigned char *m_pImgBuf = NULL;
unsigned char m_arrPreRegTemps[ENROLLCNT][MAX_TEMPLATE_SIZE];
unsigned int m_arrPreTempsLen[3];
int m_nLastRegTempLen = 0;
unsigned char m_szLastRegTemplate[MAX_TEMPLATE_SIZE];
int m_bIdentify = 0;
int m_bRegister = 0;
int m_tid = 0;
int m_enrollIdx = 0;








static const char * base64char = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
static int base64_decode( const char * in, unsigned char * out ){
    int i, j;
    unsigned char k;
    unsigned char temp[4];
    for ( i = 0, j = 0; in[i] != '\0' ; i += 4 )
    {
        memset( temp, 0xFF, sizeof(temp) );
        for ( k = 0 ; k < 64 ; k ++ )
        {
            if ( base64char[k] == in[i] )
                temp[0]= k;
        }
        for ( k = 0 ; k < 64 ; k ++ )
        {
            if ( base64char[k] == in[i+1] )
                temp[1]= k;
        }
        for ( k = 0 ; k < 64 ; k ++ )
        {
            if ( base64char[k] == in[i+2] )
                temp[2]= k;
        }
        for ( k = 0 ; k < 64 ; k ++ )
        {
            if ( base64char[k] == in[i+3] )
                temp[3]= k;
        }
        out[j++] = ((unsigned char)(((unsigned char)(temp[0] << 2))&0xFC)) |
            ((unsigned char)((unsigned char)(temp[1]>>4)&0x03));
        if ( in[i+2] == '=' )
            break;
        out[j++] = ((unsigned char)(((unsigned char)(temp[1] << 4))&0xF0)) |
            ((unsigned char)((unsigned char)(temp[2]>>2)&0x0F));
        if ( in[i+3] == '=' )
            break;
        out[j++] = ((unsigned char)(((unsigned char)(temp[2] << 6))&0xF0)) |
            ((unsigned char)(temp[3]&0x3F));
    }
    return j;
}
static int base64_encode(const unsigned char *in,  unsigned long len,unsigned char *out)
{
    unsigned long i, leven;
    unsigned char *p;

    p = out;
    leven = 3*(len / 3);
    for (i = 0; i < leven; i += 3)
    {
        *p++ = base64char[in[0] >> 2];
        *p++ = base64char[((in[0] & 3) << 4) + (in[1] >> 4)];
        *p++ = base64char[((in[1] & 0xf) << 2) + (in[2] >> 6)];
        *p++ = base64char[in[2] & 0x3f];
        in += 3;
    }
    /* Pad it if necessary...  */
    if (i < len)
    {
        unsigned a = in[0];
        unsigned b = (i+1 < len) ? in[1] : 0;
        unsigned c = 0;

        *p++ = base64char[a >> 2];
        *p++ = base64char[((a & 3) << 4) + (b >> 4)];
        *p++ = (i+1 < len) ? base64char[((b & 0xf) << 2) + (c >> 6)] : '=';
        *p++ = '=';
    }
    /* append a NULL byte */
    *p = '\0';
    return p - out;
}


static int WriteFile(unsigned char*buffer,int length,char*file)
{
        FILE *f=fopen(file, "wb");
        if(f)
        {

                fwrite(buffer, length, 1, f);
                fclose(f);
                return 1;
        }
        LogDebug("write failed\n");
        return -1;
}

static int readFile(unsigned char*buffer,int *length,char*file)
{
        FILE *f=fopen(file, "rb");
        if(f)
        {
                fseek(f, 0L, SEEK_END);
                int len = ftell(f);
                rewind(f);
                LogDebug("fseek len=%d\n",len);
                int _len=0;
                if ( _len =fread(buffer,1,len,f) != len)
                {
                        fclose(f);
                        LogDebug( "read length error!,len=%d,readlen=%d\n",len,_len );
                        return -1;
                }
                *length=len;
                fclose(f);
                return 1;
        }
        LogDebug("read failed\n");
        return -1;
}




static void sighandler(int signo)
{
        if(m_pImgBuf)
        {
                free(m_pImgBuf);
                m_pImgBuf = NULL;
        }
        if(m_hDevice)
        {
                ZKFPM_CloseDevice(m_hDevice);
                ZKFPM_Terminate();
        }
        LogDebug("sighandler\n");
        exit(signo);
}

void SetExitSignalHandle(void)
{
        int index;
        struct sigaction sa;
        int sigs[] = {
                SIGILL, SIGFPE, SIGABRT, SIGBUS,
                SIGSEGV, SIGHUP, SIGINT, SIGQUIT,
                SIGTERM
        };

        sa.sa_handler = sighandler;
        sigemptyset(&sa.sa_mask);
        sa.sa_flags = SA_RESETHAND;
        for(index = 0; index < sizeof(sigs)/sizeof(sigs[0]); ++index) {
                if (sigaction(sigs[index], &sa, NULL) == -1) {
                        perror("Could not set signal handler");
                }
        }
}

static void *LoadSym(void *pHandle, const char *pSymbol)
{
        void *pAPI = NULL;
        char *pErrMsg = NULL;

        pAPI = dlsym(pHandle, pSymbol);
        pErrMsg = dlerror();
        if (NULL != pErrMsg)
        {
                LogDebug("Load function error: %s\n", pErrMsg);
                return NULL;
        }

        return pAPI;
}


int Loadlib()
{
        m_libHandle = dlopen("libzkfp.so", RTLD_NOW);

        if (NULL == m_libHandle)
        {
                LogDebug("Load libzkfp failed,error:%s\n", dlerror());

                return 0;
        }

        ZKFPM_Init = (T_ZKFPM_Init)LoadSym(m_libHandle, "ZKFPM_Init");
        if (NULL == ZKFPM_Init)
        {
                LogDebug("load ZKFPM_Init failed\n");

                return 0;
        }
        else
        {
                LogDebug("load ZKFPM_Init success\n");
        }

        ZKFPM_Terminate = (T_ZKFPM_Terminate)LoadSym(m_libHandle, "ZKFPM_Terminate");
        ZKFPM_GetDeviceCount = (T_ZKFPM_GetDeviceCount)LoadSym(m_libHandle, "ZKFPM_GetDeviceCount");
        ZKFPM_OpenDevice = (T_ZKFPM_OpenDevice)LoadSym(m_libHandle, "ZKFPM_OpenDevice");
        ZKFPM_CloseDevice = (T_ZKFPM_CloseDevice)LoadSym(m_libHandle, "ZKFPM_CloseDevice");
        ZKFPM_SetParameters = (T_ZKFPM_SetParameters)LoadSym(m_libHandle, "ZKFPM_SetParameters");
        ZKFPM_GetParameters = (T_ZKFPM_GetParameters)LoadSym(m_libHandle, "ZKFPM_GetParameters");
        ZKFPM_AcquireFingerprint = (T_ZKFPM_AcquireFingerprint)LoadSym(m_libHandle, "ZKFPM_AcquireFingerprint");
        ZKFPM_DBInit = (T_ZKFPM_DBInit)LoadSym(m_libHandle, "ZKFPM_DBInit");
        ZKFPM_DBFree = (T_ZKFPM_DBFree)LoadSym(m_libHandle, "ZKFPM_DBFree");
        ZKFPM_DBMerge = (T_ZKFPM_DBMerge)LoadSym(m_libHandle, "ZKFPM_DBMerge");
        ZKFPM_DBDel = (T_ZKFPM_DBDel)LoadSym(m_libHandle, "ZKFPM_DBDel");
        ZKFPM_DBAdd = (T_ZKFPM_DBAdd)LoadSym(m_libHandle, "ZKFPM_DBAdd");
        ZKFPM_DBClear = (T_ZKFPM_DBClear)LoadSym(m_libHandle, "ZKFPM_DBClear");
        ZKFPM_DBCount = (T_ZKFPM_DBCount)LoadSym(m_libHandle, "ZKFPM_DBCount");
        ZKFPM_DBIdentify = (T_ZKFPM_DBIdentify)LoadSym(m_libHandle, "ZKFPM_DBIdentify");
        ZKFPM_DBMatch = (T_ZKFPM_DBMatch)LoadSym(m_libHandle, "ZKFPM_DBMatch");
        ZKFPM_SetLogLevel=(T_ZKFPM_SetLogLevel)LoadSym(m_libHandle, "ZKFPM_SetLogLevel");
        ZKFPM_ConfigLog=(T_ZKFPM_ConfigLog)LoadSym(m_libHandle, "ZKFPM_ConfigLog");
        return 1;
}

#include <sys/sysinfo.h>
unsigned long long GetTickCount64() {
    struct timespec ts;
    (void)clock_gettime(CLOCK_MONOTONIC, &ts);
    unsigned long long milliseconds = (ts.tv_sec*1000) + (ts.tv_nsec/1000000);
    return milliseconds;
}

void DoVerify(HANDLE handle, unsigned char *temp, int len)
{
        if(m_nLastRegTempLen > 0)	//enrolled template
        {
                if(m_bIdentify)
                {
                        int ret = ZKFP_ERR_OK;
                        unsigned int tid = 0;
                        unsigned int score = 0;
                        ret = ZKFPM_DBIdentify(handle, temp, len, &tid, &score);
                        if (ZKFP_ERR_OK != ret)
                        {
                                LogDebug("Identify failed, ret = %d\n", ret);
                        }
                        else
                        {
                                LogDebug("Identify succ, tid=%d, score=%d\n", tid, score);
                        }
                }
                else
                {
                        int ret = ZKFPM_DBMatch(handle, m_szLastRegTemplate, m_nLastRegTempLen, temp, len);
                        if (ZKFP_ERR_OK >= ret)
                        {
                                LogDebug("Verify failed, ret=%d\n", ret);
                        }
                        else
                        {
                                LogDebug("Verify succ, score=%d\n", ret);
                        }
                }
        }
        else
        {
                LogDebug("Please register first\n");
        }
}

int DoRegister(HANDLE handle, unsigned char* temp, int len)
{
        int ret = 0;
        if(m_enrollIdx >= ENROLLCNT)
        {
                m_enrollIdx = 0;	//restart enroll
                return 1;
        }
        if(m_enrollIdx > 0)
        {
                ret = ZKFPM_DBMatch(m_hDBCache, m_arrPreRegTemps[m_enrollIdx-1], m_arrPreTempsLen[m_enrollIdx-1], temp, len);
                LogDebug("ZKFPM_DBMatch ret=%d\n", ret);
                if(ZKFP_ERR_OK >= ret)
                {
                        m_enrollIdx = 0;
                        LogDebug("Resigter failed, please place the same finger\n");
                        return 1;
                }
        }
        m_arrPreTempsLen[m_enrollIdx] = len;
        memcpy(m_arrPreRegTemps[m_enrollIdx], temp, len);
        if(++m_enrollIdx >= ENROLLCNT)
        {
                int ret = 0;
                unsigned char szRegTemp[MAX_TEMPLATE_SIZE] = {0x0};
                unsigned int cbRegTemp = MAX_TEMPLATE_SIZE;
                ret = ZKFPM_DBMerge(m_hDBCache, m_arrPreRegTemps[0], m_arrPreRegTemps[1], m_arrPreRegTemps[2], szRegTemp, &cbRegTemp);
                m_enrollIdx = 0;
                if(ZKFP_ERR_OK == ret)
                {
                        unsigned char out[3096];
                        memset(out,0x0,3096);
                        ret =base64_encode((const unsigned char *)szRegTemp,  (unsigned long) cbRegTemp,(unsigned char *)out);
                        WriteFile(out,ret,(char*)"data/template.txt");


                        ret = ZKFPM_DBAdd(m_hDBCache, m_tid++, szRegTemp, cbRegTemp);

                        if(ZKFP_ERR_OK == ret)
                        {
                                unsigned int result;
                                memcpy(m_szLastRegTemplate, szRegTemp, cbRegTemp);
                                m_nLastRegTempLen = cbRegTemp;
                                ZKFPM_DBCount(m_hDBCache, &result);
                                LogDebug("Register tid=%d succ, DBCount=%d\n", m_tid-1, result);
                        }
                        else
                        {
                                LogDebug("ZKFPM_DBAdd failed, ret=%d\n", ret);
                        }
                }
                else
                {
                        LogDebug("Register failed, ZKFPM_DBMerge=%d\n", ret);
                }
                return 1;
        }
        else
        {
                LogDebug("Please still place %d times\n", ENROLLCNT-m_enrollIdx);
                return 0;
        }
}

int main(int argc, char *argv[])
{
        int m_imgFPWidth = 0;
        int m_imgFPHeight = 0;
        int m_bRegister = 0;
        int ret = 0;
        char cFun;

        if(!Loadlib())
        {
                return 0;
        }

        SetExitSignalHandle();


        //ZKFPM_SetLogLevel(LOG_DEBUG);
        //ZKFPM_SetLogLevel(LOG_ERROR);
        //ZKFPM_ConfigLog(LOG_DEBUG,LOG_TYPE_FILE,(char*)"log.txt");


        if((ret = ZKFPM_Init()) != ZKFP_ERR_OK)
        {
                LogDebug("Init ZKFPM failed, ret=%d\n", ret);
                return 0;
        }
        LogDebug("device count=%d\n", ZKFPM_GetDeviceCount());
        if((m_hDevice = ZKFPM_OpenDevice(0) ) == NULL)
        {
                LogDebug("Open device failed\n");
                ZKFPM_Terminate();
                return 0;
        }
        char paramValue[4] = {0x0};
        unsigned int cbParamValue = 4;
        ZKFPM_GetParameters(m_hDevice, 202, (unsigned char*)paramValue, &cbParamValue);
        int version=*((int *)paramValue);
        LogDebug("version=%d.%d\n",(version&0xFF00)>>8,version&0xFF);


        m_hDBCache = ZKFPM_DBInit();
        if (NULL == m_hDBCache)
        {
                LogDebug("Create DBCache failed\n");
                ZKFPM_CloseDevice(m_hDevice);
                ZKFPM_Terminate();
                return 0;
        }


        memset(paramValue, 0x0, 4);
        cbParamValue = 4;
        ZKFPM_GetParameters(m_hDevice, 1, (unsigned char*)paramValue, &cbParamValue);
        m_imgFPWidth=*((int *)paramValue);
        LogDebug("width=%d\n",m_imgFPWidth);

        memset(paramValue, 0x0, 4);
        cbParamValue =4;
        ZKFPM_GetParameters(m_hDevice, 2, (unsigned char*)paramValue, &cbParamValue);
        m_imgFPHeight=*((int *)paramValue);
         LogDebug("height=%d\n",m_imgFPHeight);

        int imageBufferSize = m_imgFPWidth*m_imgFPHeight;
        LogDebug("imgaeWidth=%d,imageHeight=%d,imageBurrfersize=%d\n",m_imgFPWidth,m_imgFPHeight,imageBufferSize);

        m_pImgBuf = (unsigned char *)malloc(imageBufferSize);
        m_nLastRegTempLen = 0;
        memset(&m_szLastRegTemplate, 0x0, sizeof(m_szLastRegTemplate));

        LogDebug("Init Succ\n");
        m_tid = 1;
        m_enrollIdx = 0;

        while(1)
        {
                LogDebug("Please input key\n['r' or 'R']: Register\n['v' or 'V']: Verify]\n['i' or 'I']: Identify\n['e' or 'E']: Exit\n");

                scanf("%s", &cFun);

                if(('R' == cFun) || ('r' == cFun)) //Register
                {
                        m_bRegister = 1;
                        LogDebug("Doing resiger, Please place finger 3 times\n");
                }
                else if(('V' == cFun) || ('v' == cFun)) //Verify
                {
                        m_bRegister = 0;
                        m_bIdentify = 0;
                        LogDebug("Doing verify, Please place finger\n");
                }
                else if(('I' == cFun) || ('i' == cFun)) //Identify
                {
                        m_bRegister = 0;
                        m_bIdentify = 1;
                        LogDebug("Doing identify, Please place finger\n");
                }
                else if(('E' == cFun) || ('e' == cFun))
                {
                        break;
                }
                else
                {
                        LogDebug("Invalid key\n");
                        continue;
                }

                int count=0;
                while(1)
                {
                        unsigned char szTemplate[MAX_TEMPLATE_SIZE];
                        unsigned int tempLen = MAX_TEMPLATE_SIZE;
                        unsigned long long nTick = 0;
                        nTick = GetTickCount64();

                        int ret = ZKFPM_AcquireFingerprint(m_hDevice, m_pImgBuf, imageBufferSize, szTemplate, &tempLen);
                        if (ZKFP_ERR_OK == ret)
                        {
                                LogDebug("==>m_imgFPWidth=%d,m_imgHeight=%d\n",m_imgFPWidth,m_imgFPHeight);
                                char  imageName[100];
                                sprintf(imageName,"data/image-%d.bmp",count++);
                                LogDebug("get picture data/image-%d.bmp\n",count);
                                WriteBitmapFile(m_pImgBuf,m_imgFPWidth,m_imgFPHeight,imageName );

                                LogDebug("ZKFPM_AcquireFingerprint ret=%d, tempLen=%d, time=%d\n", ret, tempLen, GetTickCount64()-nTick);
                                if(m_bRegister) //Register
                                {
                                        if(1 == DoRegister(m_hDBCache, szTemplate, tempLen))
                                        {
                                                break;
                                        }
                                }
                                else	//Identify
                                {
                                        DoVerify(m_hDBCache, szTemplate, tempLen);
                                        break;
                                }
                        }
			else
			{
				LogDebug("AcquireFinger ret=%d\n",ret);
			}
                        usleep(100000);
                }
        }

        if(m_pImgBuf)
        {
                free(m_pImgBuf);
                m_pImgBuf = NULL;
        }
        if(m_hDevice)
        {
                ZKFPM_CloseDevice(m_hDevice);
                ZKFPM_Terminate();
        }
        LogDebug("Exit\n");
        return 1;
}
