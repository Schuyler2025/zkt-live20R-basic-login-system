from ctypes import *
from PIL import Image
import numpy as np
import ctypes
import sys
import time 
import base64
dll = cdll.LoadLibrary("libzkfp.so")
fingerId = 1

def Getch():
    def _GetchUnix():
        import sys, tty, termios
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    def _GetchWindows():
        import msvcrt
        return msvcrt.getch()

    try:
        impl = _GetchWindows()
    except ImportError:
        impl = _GetchUnix()
    return impl


def saveImage(fpimage, width, height):
    image_array = np.array(fpimage, dtype=np.uint8)
    image_array = image_array.reshape((height, width))
    image = Image.fromarray(image_array, 'L')
    image.save('fingerprint.bmp')
def doRegister(devHandle, dbHandle):
    global fingerId
    print("doRegister")
    fptemplate = (c_ubyte*2048)()
    fptemplate1 = (c_ubyte*2048)()
    cbFpTemplate1 = 0
    fptemplate2 = (c_ubyte*2048)()
    cbFpTemplate2 = 0
    fptemplate3 = (c_ubyte*2048)()
    cbFpTemplate3 = 0
    size = c_int(2048)
    enrollIndex = 0
    print("press you finger 3 times")
    while enrollIndex < 3:
        time.sleep(0.1)
        size.value = 2048
        ret = dll.ZKFPM_AcquireFingerprint(c_void_p(devHandle), fpimage, 300*400, fptemplate, pointer(size))
        if ret == 0:
            data_bytes = bytes(fptemplate[0:size.value])
            # 使用base64模块进行编码
            encoded_data = base64.b64encode(data_bytes)
            print(encoded_data)

            print(str(3-enrollIndex-1) + "times")
            saveImage(fpimage, width.value, height.value)
            if enrollIndex == 0:
                ctypes.memmove(ctypes.addressof(fptemplate1), ctypes.addressof(fptemplate), size.value)
                cbFpTemplate1 = size.value
                enrollIndex += 1
            elif enrollIndex == 1:
                ctypes.memmove(ctypes.addressof(fptemplate2), ctypes.addressof(fptemplate), size.value)
                cbFpTemplate2 = size.value
                ret = dll.ZKFPM_DBMatch(c_void_p(dbHandle), fptemplate1, cbFpTemplate1 , fptemplate2, cbFpTemplate2)
                if (ret <= 0):
                    print("enroll failed, match failed");
                    return
                enrollIndex += 1
            elif enrollIndex == 2:
                ctypes.memmove(ctypes.addressof(fptemplate3), ctypes.addressof(fptemplate), size.value)
                cbFpTemplate3 = size.value
                ret = dll.ZKFPM_DBMatch(c_void_p(dbHandle), fptemplate1, cbFpTemplate1 , fptemplate3, cbFpTemplate3)
                if (ret <= 0):
                    print("enroll failed, match failed");
                    return
                regTemplate = (c_ubyte*2048)()
                cbRegTemplate = c_int(2048)
                ret = dll.ZKFPM_DBMerge(c_void_p(dbHandle),  fptemplate1,  
                                           fptemplate2, fptemplate3,
                                            regTemplate, pointer(cbRegTemplate))
                if (ret != 0):
                    print("enroll failed, merge failed");
                    return
                # 实际开发需保存regTemplate到数据库中，算法初始化时将全部已登记模板调用ZKFPM_DBAdd 加载到内存中
                ret = dll.ZKFPM_DBAdd(c_void_p(dbHandle), fingerId, regTemplate, cbRegTemplate.value)
                if (ret != 0):
                    print("enroll failed, add failed");
                    return
                fingerId += 1
                print("enroll success")
                return
                    

def doIdentify(devHandle, dbHandle):
    print("doIdentify")
    fptemplate = (c_ubyte*2048)()
    size = c_int(2048)
    fingerIdRet = c_int(0)
    scoreRet = c_int(0)
    size = c_int(2048)
    print("press you finger")
    while True:
        time.sleep(0.1)
        size.value = 2048
        ret = dll.ZKFPM_AcquireFingerprint(c_void_p(devHandle), fpimage, 300*400, fptemplate, pointer(size))
        if ret == 0:
            data_bytes = bytes(fptemplate[0:size.value])
            # 使用base64模块进行编码
            encoded_data = base64.b64encode(data_bytes)
            print(encoded_data)
            ret = dll.ZKFPM_DBIdentify(c_void_p(dbHandle), fptemplate, size.value, pointer(fingerIdRet), pointer(scoreRet))
            if (ret == 0):
                print("identify success, fingerId=" + str(fingerIdRet.value) + " score=" + str(scoreRet.value))
                return
            else:
                print("identify failed")
            return    


ret = dll.ZKFPM_Init()
print("ZKFPM_Init ret=" + str(ret))
if 0 != ret:
    quit

dev_count = dll.ZKFPM_GetDeviceCount()
print("ZKFPM_GetDeviceCount ret=" + str(dev_count))

dll.ZKFPM_OpenDevice.restype = c_void_p
handle = dll.ZKFPM_OpenDevice(0)
if handle is None:
    print("ZKFPM_OpenDevice failed")
    dll.ZKFPM_Terminate()
    exit(0)

dll.ZKFPM_DBInit.restype = c_void_p
dbHandle = dll.ZKFPM_DBInit()
width = c_int(0)
size = c_int(4)
ret = dll.ZKFPM_GetParameters(c_void_p(handle), 1, pointer(width), pointer(size))
print("width=" + str(width))

height = c_int(0)
size = c_int(4)
ret = dll.ZKFPM_GetParameters(c_void_p(handle), 2, pointer(height), pointer(size))
print("height=" + str(height))

sn = create_string_buffer(128)
size = c_int(64)
ret = dll.ZKFPM_GetParameters(c_void_p(handle), 1103, sn, pointer(size))
print("sn=" + repr(sn.value))

fpimage = (c_ubyte * width.value*height.value)()
bContinue = True
while bContinue:
    print("press r/R to register a fingerprint\n")
    print("press i/I to identify a fingerprint\n")
    print("press e/E to exit\n")
    time.sleep(0.1)

    key = Getch()
    if key == 'r' or key == 'R':
        doRegister(handle, dbHandle)
    if key == 'i' or key == 'I':
        doIdentify(handle, dbHandle)
    if key == 'e' or key == 'E':
        bContinue = False
    key = ''     
print("exit...")
dll.ZKFPM_CloseDevice(c_void_p(handle))
dll.ZKFPM_Terminate()


