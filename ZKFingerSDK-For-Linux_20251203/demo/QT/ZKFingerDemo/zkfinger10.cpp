#include "zkfinger10.h"

ZKFinger10::ZKFinger10()
{
    hLibrary = NULL;
    pBIOKEY_INIT_SIMPLE = NULL;
    pBIOKEY_CLOSE = NULL;
    pBIOKEY_EXTRACT = NULL;
    pBIOKEY_GETLASTQUALITY = NULL;
    pBIOKEY_GENTEMPLATE = NULL;
    pBIOKEY_VERIFY = NULL;
    pBIOKEY_DB_CLEAR = NULL;
    pBIOKEY_DB_ADD = NULL;
    pBIOKEY_DB_DEL = NULL;
    pBIOKEY_DB_COUNT = NULL;
    pBIOKEY_IDENTIFYTEMP = NULL;
    pBIOKEY_TEMPLATELEN = NULL;
    pBIOKEY_SET_PARAMETER = NULL;
    pBIOKEY_EXTRACT_GRAYSCALEDATA = NULL;

    m_hZKFinger = NULL;
}

ZKFinger10::~ZKFinger10()
{
    if (NULL != m_hZKFinger && NULL != pBIOKEY_CLOSE)
    {
        pBIOKEY_CLOSE(m_hZKFinger);
        m_hZKFinger = NULL;
    }
    freeZKFinger10();
}

bool ZKFinger10::loadZKFinger10()
{
    if (NULL != hLibrary)
    {
        return true;
    }
    hLibrary = LoadLibraryA("libzkfp.so");
    if (NULL == hLibrary)
    {
        return false;
    }
    pBIOKEY_INIT_SIMPLE = (PBIOKEY_INIT_SIMPLE)GetProcAddress(hLibrary, "BIOKEY_INIT_SIMPLE");
    pBIOKEY_CLOSE = (PBIOKEY_CLOSE)GetProcAddress(hLibrary, "BIOKEY_CLOSE");
    pBIOKEY_EXTRACT = (PBIOKEY_EXTRACT)GetProcAddress(hLibrary, "BIOKEY_EXTRACT");
    pBIOKEY_GETLASTQUALITY = (PBIOKEY_GETLASTQUALITY)GetProcAddress(hLibrary, "BIOKEY_GETLASTQUALITY");
    pBIOKEY_GENTEMPLATE = (PBIOKEY_GENTEMPLATE)GetProcAddress(hLibrary, "BIOKEY_GENTEMPLATE");
    pBIOKEY_VERIFY = (PBIOKEY_VERIFY)GetProcAddress(hLibrary, "BIOKEY_VERIFY");
    pBIOKEY_DB_CLEAR = (PBIOKEY_DB_CLEAR)GetProcAddress(hLibrary, "BIOKEY_DB_CLEAR");
    pBIOKEY_DB_ADD = (PBIOKEY_DB_ADD)GetProcAddress(hLibrary, "BIOKEY_DB_ADD");
    pBIOKEY_DB_DEL = (PBIOKEY_DB_DEL)GetProcAddress(hLibrary, "BIOKEY_DB_DEL");
    pBIOKEY_DB_COUNT = (PBIOKEY_DB_COUNT)GetProcAddress(hLibrary, "BIOKEY_DB_COUNT");
    pBIOKEY_IDENTIFYTEMP = (PBIOKEY_IDENTIFYTEMP)GetProcAddress(hLibrary, "BIOKEY_IDENTIFYTEMP");
    pBIOKEY_TEMPLATELEN = (PBIOKEY_TEMPLATELEN)GetProcAddress(hLibrary, "BIOKEY_TEMPLATELEN");
    pBIOKEY_SET_PARAMETER = (PBIOKEY_SET_PARAMETER)GetProcAddress(hLibrary, "BIOKEY_SET_PARAMETER");
    pBIOKEY_EXTRACT_GRAYSCALEDATA = (PBIOKEY_EXTRACT_GRAYSCALEDATA)GetProcAddress(hLibrary, "BIOKEY_EXTRACT_GRAYSCALEDATA");
    if (NULL == pBIOKEY_INIT_SIMPLE)
    {
        freeZKFinger10();
        return false;
    }
    return true;
}

void ZKFinger10::freeZKFinger10()
{
    if (NULL != hLibrary)
    {
        FreeLibrary(hLibrary);
        hLibrary = NULL;
    }
    pBIOKEY_INIT_SIMPLE = NULL;
    pBIOKEY_CLOSE = NULL;
    pBIOKEY_EXTRACT = NULL;
    pBIOKEY_GETLASTQUALITY = NULL;
    pBIOKEY_GENTEMPLATE = NULL;
    pBIOKEY_VERIFY = NULL;
    pBIOKEY_DB_CLEAR = NULL;
    pBIOKEY_DB_ADD = NULL;
    pBIOKEY_DB_DEL = NULL;
    pBIOKEY_DB_COUNT = NULL;
    pBIOKEY_IDENTIFYTEMP = NULL;
    pBIOKEY_TEMPLATELEN = NULL;
    pBIOKEY_SET_PARAMETER = NULL;
    pBIOKEY_EXTRACT_GRAYSCALEDATA = NULL;
}

bool ZKFinger10::init(int width, int height)
{
    if (!loadZKFinger10())
    {
        return false;
    }
    m_hZKFinger = pBIOKEY_INIT_SIMPLE(0, width, height, 0);
    if (NULL == m_hZKFinger)
    {
        return false;
    }
    return true;
}

void ZKFinger10::free()
{
    if (NULL != m_hZKFinger)
    {
        pBIOKEY_CLOSE(m_hZKFinger);
        m_hZKFinger = NULL;
    }
}

int ZKFinger10::extract(unsigned char* pixels, unsigned char* pTemplate)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_EXTRACT(m_hZKFinger, pixels, pTemplate, 0);
}

int ZKFinger10::extract2(unsigned char* pixels, int width, int height, unsigned char* pTemplate, int maxLen)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_EXTRACT_GRAYSCALEDATA(m_hZKFinger, pixels, width, height, pTemplate, maxLen, 0);
}

int ZKFinger10::getLastQuality()
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_GETLASTQUALITY(m_hZKFinger);
}

int ZKFinger10::genRegTemplate(unsigned char *Templates[], int TmpCount, unsigned char *pRegTemplate)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_GENTEMPLATE(m_hZKFinger, Templates, TmpCount, pRegTemplate);
}

int ZKFinger10::verify(unsigned char* pTemplate1, unsigned char* pTemplate2)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_VERIFY(m_hZKFinger, pTemplate1, pTemplate2);
}

int ZKFinger10::dbClear()
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_DB_CLEAR(m_hZKFinger);
}

int ZKFinger10::dbAdd(int tid, int templateLen, unsigned char* pRegTemplate)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_DB_ADD(m_hZKFinger, tid, templateLen, pRegTemplate);
}

int ZKFinger10::dbDel(int tid)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_DB_DEL(m_hZKFinger, tid);
}

int ZKFinger10::dbCount()
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_DB_COUNT(m_hZKFinger);
}

int ZKFinger10::dbIdentify(unsigned char* pTemplate, int* tid, int* score)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_IDENTIFYTEMP(m_hZKFinger, pTemplate, tid, score);
}

int ZKFinger10::getTemplateLength(unsigned char* pTemplate)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_TEMPLATELEN(pTemplate);
}

int ZKFinger10::setParameter(int code, int value)
{
    if (NULL == m_hZKFinger)
    {
        return -1;
    }
    return pBIOKEY_SET_PARAMETER(m_hZKFinger, code, value);
}

