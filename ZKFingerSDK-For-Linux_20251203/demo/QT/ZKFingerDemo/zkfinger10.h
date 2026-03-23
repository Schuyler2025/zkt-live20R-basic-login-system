#ifndef ZKFINGER10_H
#define ZKFINGER10_H
#include <stdio.h>

#ifndef _WIN32
#include <dlfcn.h>
#define	GetProcAddress(x, y) dlsym((x), (y))
#define HMODULE void *
#define FreeLibrary dlclose
#define LoadLibraryA(a) dlopen(a, RTLD_LAZY)
#else
#include <windows.h>
#endif

#ifndef APICALL
#ifdef _WIN32
#define APICALL __stdcall
#else
#define APICALL
#endif
#endif

typedef void* (APICALL *PBIOKEY_INIT_SIMPLE)(int License, int width, int height, unsigned char *Buffer);
typedef int (APICALL *PBIOKEY_CLOSE)(void* Handle);

typedef int (APICALL *PBIOKEY_EXTRACT)(void* Handle, unsigned char* PixelsBuffer, unsigned char *Template, int PurposeMode);

typedef int (APICALL *PBIOKEY_GETLASTQUALITY)(void* Handle);

typedef int (APICALL *PBIOKEY_GENTEMPLATE)(void* Handle, unsigned char *Templates[], int TmpCount, unsigned char *GTemplate);

typedef int (APICALL *PBIOKEY_VERIFY)(void* Handle, unsigned char *Template1, unsigned char *Template2);

typedef int (APICALL *PBIOKEY_DB_CLEAR)(void* Handle);
typedef int (APICALL *PBIOKEY_DB_ADD)(void* Handle, int TID, int TempLength, unsigned char *Template);
typedef int (APICALL *PBIOKEY_DB_DEL)(void* Handle, int TID);
typedef int (APICALL *PBIOKEY_DB_COUNT)(void* Handle);

typedef int (APICALL *PBIOKEY_IDENTIFYTEMP)(void* Handle, unsigned char *Template, int *TID, int *Score);

typedef int (APICALL *PBIOKEY_TEMPLATELEN)(unsigned char *Template);
typedef int (APICALL *PBIOKEY_SET_PARAMETER)(void* Handle, int ParameterCode, int ParameterValue);
typedef int (APICALL *PBIOKEY_EXTRACT_GRAYSCALEDATA)(void* Handle, unsigned char* PixelsBuffer, int width, int height, unsigned char* Template, int maxTmpLen, int PurposeMode);

class ZKFinger10
{
public:
    ZKFinger10();
    ~ZKFinger10();

    bool loadZKFinger10();
    void freeZKFinger10();

    bool init(int width, int height);
    void free();
    int extract(unsigned char* pixels, unsigned char* pTemplate);
    int extract2(unsigned char* pixels, int width, int height, unsigned char* pTemplate, int maxLen);
    int getLastQuality();
    int genRegTemplate(unsigned char *Templates[], int TmpCount, unsigned char *pRegTemplate);
    int verify(unsigned char* pTemplate1, unsigned char* pTemplate2);
    int dbClear();
    int dbAdd(int tid, int templateLen, unsigned char* pRegTemplate);
    int dbDel(int tid);
    int dbCount();
    int dbIdentify(unsigned char* pTemplate, int* tid, int* score);
    int getTemplateLength(unsigned char* pTemplate);
    int setParameter(int code, int value);

private:
    HMODULE hLibrary;
    PBIOKEY_INIT_SIMPLE pBIOKEY_INIT_SIMPLE;
    PBIOKEY_CLOSE pBIOKEY_CLOSE;
    PBIOKEY_EXTRACT pBIOKEY_EXTRACT;
    PBIOKEY_GETLASTQUALITY pBIOKEY_GETLASTQUALITY;
    PBIOKEY_GENTEMPLATE pBIOKEY_GENTEMPLATE;
    PBIOKEY_VERIFY pBIOKEY_VERIFY;
    PBIOKEY_DB_CLEAR pBIOKEY_DB_CLEAR;
    PBIOKEY_DB_ADD pBIOKEY_DB_ADD;
    PBIOKEY_DB_DEL pBIOKEY_DB_DEL;
    PBIOKEY_DB_COUNT pBIOKEY_DB_COUNT;
    PBIOKEY_IDENTIFYTEMP pBIOKEY_IDENTIFYTEMP;
    PBIOKEY_TEMPLATELEN pBIOKEY_TEMPLATELEN;
    PBIOKEY_SET_PARAMETER pBIOKEY_SET_PARAMETER;
    PBIOKEY_EXTRACT_GRAYSCALEDATA pBIOKEY_EXTRACT_GRAYSCALEDATA;

    void* m_hZKFinger;
};

#endif // ZKFINGER10_H
