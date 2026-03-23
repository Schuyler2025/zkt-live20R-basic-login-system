#include "fpsensor.h"
#include <stdio.h>


#ifndef _WIN32
#define ZKSENSOR_LIBNAME "libzkfpcap.so"
#else
#define ZKSENSOR_LIBNAME "libzkfpcap.dll"
#endif

FPSensor::FPSensor()
{
    hLibrary = NULL;
    psensorEnumDevices = NULL;
    psensorOpen = NULL;
    psensorClose = NULL;
    psensorRebootEx = NULL;
    psensorCapture = NULL;
    psensorGetParameter = NULL;
    psensorSetParameter = NULL;
    psensorGetParameterEx = NULL;
    psensorSetParameterEx  = NULL;
    psensorReboot = NULL;
    psensorStatus = NULL;
    psensorSetLogLevel = NULL;
    psensorConfigLog = NULL;
}

FPSensor::~FPSensor()
{
    FreeSensorLibrary();
}

bool FPSensor::LoadSensorLibrary()
{
    if (NULL != hLibrary)
    {
        return true;
    }
    hLibrary = LoadLibraryA(ZKSENSOR_LIBNAME);
    if (NULL == hLibrary)
    {
        return false;
    }

    psensorEnumDevices = (PsensorEnumDevices)GetProcAddress(hLibrary, "sensorEnumDevices");
    psensorOpen = (PsensorOpen)GetProcAddress(hLibrary, "sensorOpen");
    psensorClose = (PsensorClose)GetProcAddress(hLibrary, "sensorClose");
    psensorRebootEx = (PsensorRebootEx)GetProcAddress(hLibrary, "sensorRebootEx");
    psensorCapture = (PsensorCapture)GetProcAddress(hLibrary, "sensorCapture");
    psensorGetParameter = (PsensorGetParameter)GetProcAddress(hLibrary, "sensorGetParameter");
    psensorSetParameter = (PsensorSetParameter)GetProcAddress(hLibrary, "sensorSetParameter");
    psensorGetParameterEx = (PsensorGetParameterEx)GetProcAddress(hLibrary, "sensorGetParameterEx");
    psensorSetParameterEx  = (PsensorSetParameterEx)GetProcAddress(hLibrary, "sensorSetParameterEx");
    psensorReboot = (PsensorReboot)GetProcAddress(hLibrary, "sensorReboot");
    psensorStatus = (PsensorStatus)GetProcAddress(hLibrary, "sensorStatus");
    psensorSetLogLevel = (PsensorSetLogLevel)GetProcAddress(hLibrary, "sensorSetLogLevel");
    psensorConfigLog = (PsensorConfigLog)GetProcAddress(hLibrary, "sensorConfigLog");
    if (NULL == psensorOpen)
    {
        FreeSensorLibrary();
        return false;
    }
    return true;
}

void FPSensor::FreeSensorLibrary()
{
    if (NULL != hLibrary)
    {
        FreeLibrary(hLibrary);
        hLibrary = NULL;
    }
    psensorEnumDevices = NULL;
    psensorOpen = NULL;
    psensorClose = NULL;
    psensorRebootEx = NULL;
    psensorCapture = NULL;
    psensorGetParameter = NULL;
    psensorSetParameter = NULL;
    psensorGetParameterEx = NULL;
    psensorSetParameterEx  = NULL;
    psensorReboot = NULL;
    psensorStatus = NULL;
    psensorSetLogLevel = NULL;
    psensorConfigLog = NULL;
}

int FPSensor::sensorEnmuDevices(TXUSBDevice deviceList[], int nMaxCount)
{
    if (!LoadSensorLibrary())
    {
        return 0;
    }
   psensorSetLogLevel(2);
    //psensorConfigLog(2,2,"log.txt");
    return psensorEnumDevices(deviceList, nMaxCount);
}

void* FPSensor::sensorOpen(PXUSBDevice device)
{
    if (!LoadSensorLibrary())
    {
        return NULL;
    }
    return psensorOpen(device);
}

int FPSensor::sensorClose(void *handle)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorClose(handle);
}

int FPSensor::sensorRebootEx(PXUSBDevice device)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorRebootEx(device);
}

int FPSensor::sensorCapture(void *handle, unsigned char *imageBuffer, int imageBufferSize)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorCapture(handle, imageBuffer, imageBufferSize);
}

int FPSensor::sensorGetParameter(void *handle, int paramCode)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorGetParameter(handle, paramCode);
}

int FPSensor::sensorSetParameter(void *handle, int paramCode, int paramValue)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorSetParameter(handle, paramCode, paramValue);
}

int FPSensor::sensorGetParameterEx(void *handle, int paramCode, char *paramValue, int *paramLen)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorGetParameterEx(handle, paramCode, paramValue, paramLen);
}

int FPSensor::sensorSetParameterEx(void *handle, int paramCode, char *paramValue, int paramLen)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorSetParameterEx(handle, paramCode, paramValue, paramLen);
}

int FPSensor::sensorReboot(void* handle)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorReboot(handle);
}

int FPSensor::sensorStatus(void* handle)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
    return psensorStatus(handle);
}

int FPSensor::sensorSetLogLevel(int logLevel)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
     psensorSetLogLevel(logLevel);
    return 1;
}

int FPSensor::sensorConfigLog(int logLevel, int logType, char *fileName)
{
    if (!LoadSensorLibrary())
    {
        return -1;
    }
     psensorConfigLog(logLevel,logType,fileName);
    return 1;
}


