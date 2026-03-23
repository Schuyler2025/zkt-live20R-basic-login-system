#ifndef FPSENSOR_H
#define FPSENSOR_H

#ifndef _WIN32
#include <dlfcn.h>
#define	GetProcAddress(x, y) dlsym((x), (y))
#define HMODULE void *
#define FreeLibrary dlclose
#define LoadLibraryA(a) dlopen(a, RTLD_LAZY)
#else
#include <windows.h>
#endif

#pragma pack(push,1)
typedef struct _XUSBDevice
{
    /** vendor-id */
    unsigned short vid;
    /** product-id */
    unsigned short pid;
    /** serialnumber */
    char szSerialNumber[64];
    /** bus number */
    unsigned int bus_number;
    /** device address */
    unsigned int device_address;
#ifdef _WIN32
    /** 1 means usbscsi */
    int  isUSBSCSI;
    /** device path */
    char szDevicePath[512];
    /** drive	*/
    char chDrive;
#endif
    /** multi-device relation */
    void* extraPtr;
}TXUSBDevice, *PXUSBDevice;

#pragma pack(pop)

#ifndef APICALL
#ifdef _WIN32
#define APICALL __stdcall
#else
#define APICALL
#endif
#endif



typedef int (*PsensorEnumDevices)(PXUSBDevice deviceList, int nMaxCount);
typedef void* (*PsensorOpen)(PXUSBDevice device);
typedef int (*PsensorClose)(void *handle);
typedef int (*PsensorRebootEx)(PXUSBDevice device);
typedef int (*PsensorCapture)(void *handle, unsigned char *imageBuffer, int imageBufferSize);

typedef int (*PsensorGetParameter)(void *handle, int paramCode);

typedef int (*PsensorSetParameter)(void *handle, int paramCode, int paramValue);

typedef int (*PsensorGetParameterEx)(void *handle, int paramCode, char *paramValue, int *paramLen);

typedef int (*PsensorSetParameterEx)(void *handle, int paramCode, char *paramValue, int paramLen);

typedef int (*PsensorReboot)(void* handle);

typedef int (*PsensorStatus)(void* handle);

typedef void (*PsensorSetLogLevel)(int nLevel);

typedef void (*PsensorConfigLog)(int nLevel, int nType, char *fileName);


class FPSensor
{
public:
    FPSensor();
    ~FPSensor();

    bool LoadSensorLibrary();
    void FreeSensorLibrary();

    int sensorEnmuDevices(TXUSBDevice deviceList[], int nMaxCount);

    void* sensorOpen(PXUSBDevice device);

    int sensorClose(void *handle);

    int sensorRebootEx(PXUSBDevice device);

    int sensorCapture(void *handle, unsigned char *imageBuffer, int imageBufferSize);

    int sensorGetParameter(void *handle, int paramCode);

    int sensorSetParameter(void *handle, int paramCode, int paramValue);

    int sensorGetParameterEx(void *handle, int paramCode, char *paramValue, int *paramLen);

    int sensorSetParameterEx(void *handle, int paramCode, char *paramValue, int paramLen);

    int sensorReboot(void* handle);

    int sensorStatus(void* handle);
    
    int sensorSetLogLevel(int logLevel);

    int sensorConfigLog(int logLevel, int logType, char *fileName);


private:
    HMODULE hLibrary;
    PsensorEnumDevices psensorEnumDevices;
    PsensorOpen psensorOpen;
    PsensorClose psensorClose;
    PsensorRebootEx psensorRebootEx;
    PsensorCapture psensorCapture;
    PsensorGetParameter psensorGetParameter;
    PsensorSetParameter psensorSetParameter;
    PsensorGetParameterEx psensorGetParameterEx;
    PsensorSetParameterEx psensorSetParameterEx;
    PsensorReboot psensorReboot;
    PsensorStatus psensorStatus;
    PsensorSetLogLevel psensorSetLogLevel;
    PsensorConfigLog psensorConfigLog;
};

#endif // FPSENSOR_H
