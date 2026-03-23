using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Runtime.InteropServices;
using System.IO;

namespace libzkfpcsharp
{
    public class zkfp2
    {
#if WINDOWS
    const string libzkfp_file_name = "libzkfp.dll";
#else
    const string libzkfp_file_name = "libzkfp.so";
#endif
        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_Init();

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_Terminate();

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_GetDeviceCount();

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static IntPtr ZKFPM_OpenDevice(int index);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_CloseDevice(IntPtr handle);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_GetCaptureParamsEx(IntPtr handle, ref int width, ref int height, ref int dpi);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_SetParameters(IntPtr handle, int nParamCode, byte[] paramValue, int cbParamValue);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_GetParameters(IntPtr handle, int nParamCode, byte[] paramValue, ref int cbParamValue);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_AcquireFingerprint(IntPtr handle, byte[] fpImage, UInt32 cbFPImage, byte[] fpTemplate, ref int cbTemplate);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static IntPtr ZKFPM_CreateDBCache();

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_CloseDBCache(IntPtr hDBCache);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_GenRegTemplate(IntPtr hDBCache, byte[] temp1, byte[] temp2, byte[] temp3, byte[] regTemp, ref int cbRegTemp);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_AddRegTemplateToDBCache(IntPtr hDBCache, UInt32 fid, byte[] fpTemplate, UInt32 cbTemplate);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_DelRegTemplateFromDBCache(IntPtr hDBCache, UInt32 fid);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_ClearDBCache(IntPtr hDBCache);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_GetDBCacheCount(IntPtr hDBCache, ref int count);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_Identify(IntPtr hDBCache, byte[] fpTemplate, UInt32 cbTemplate, ref int FID, ref int score);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_VerifyByID(IntPtr hDBCache, UInt32 fid, byte[] fpTemplate, UInt32 cbTemplate);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_MatchFinger(IntPtr hDBCache, byte[] fpTemplate1, UInt32 cbTemplate1, byte[] fpTemplate2, UInt32 cbTemplate2);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_ExtractFromImage(IntPtr hDBCache, String FilePathName, int DPI, byte[] fpTemplate, ref int cbTemplate);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_AcquireFingerprintImage(IntPtr hDBCache, byte[] fpImage, UInt32 cbFPImage);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_Base64ToBlob(String src, IntPtr blob, UInt32 cbBlob);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_BlobToBase64(IntPtr src, UInt32 cbSrc, StringBuilder dst, UInt32 cbDst);


        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_DBSetParameter(IntPtr handle, int nParamCode, int paramValue);

        [DllImport(zkfp2.libzkfp_file_name)]
        extern static int ZKFPM_DBGetParameter(IntPtr handle, int nParamCode, ref int paramValue);


        public static int Init()
        {
            int ret = ZKFPM_Init();
            return ret;
        }

        public static int Terminate()
        {
            int ret = ZKFPM_Terminate();
            return ret;
        }

        public static int GetDeviceCount()
        {
            int ret = ZKFPM_GetDeviceCount();
            return ret;
        }

        public static IntPtr OpenDevice(int index)
        {
            IntPtr handle =  ZKFPM_OpenDevice(index);
            return handle;
        }

        public static int CloseDevice(IntPtr devHandle)
        {
            int ret = ZKFPM_CloseDevice(devHandle);
            return ret;
        }


        public static int SetParameters(IntPtr devHandle, int code, byte[] pramValue, int size)
        {
            if (IntPtr.Zero == devHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            if (null == pramValue || pramValue.Length < size || size <= 0)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_PARAM;
            }
            int ret = ZKFPM_SetParameters(devHandle, code, pramValue, size);
            return ret;
        }

            public static int GetParameters(IntPtr devHandle, int code, byte[] paramValue, ref int size)
        {
            if (IntPtr.Zero == devHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            size = paramValue.Length;
            int ret = ZKFPM_GetParameters(devHandle, code, paramValue, ref size);
            return ret;
        }

        public static void WriteLog(string text)
        {

            string path = AppDomain.CurrentDomain.BaseDirectory;

            try
            {
                using (StreamWriter output = System.IO.File.AppendText("d:\\fplog\\zkfplogcsharp.log"))
                {
                    output.WriteLine(text);

                    output.Close();
                }
            }
            catch (Exception e)
            {

            }
        }

        public static int AcquireFingerprint(IntPtr devHandle, byte[] imgBuffer, byte[] template, ref int size)
        {
            if (IntPtr.Zero == devHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            size = template.Length;
            int ret = ZKFPM_AcquireFingerprint(devHandle, imgBuffer, (uint)imgBuffer.Length, template, ref size);
            return ret;
        }

        public static int AcquireFingerprintImage(IntPtr devHandle, byte[] imgbuf)
        {
            if (IntPtr.Zero == devHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }

            int ret = ZKFPM_AcquireFingerprintImage(devHandle, imgbuf, (uint)imgbuf.Length);
            return ret;
        }

        public static IntPtr DBInit()
        {
            IntPtr ret = ZKFPM_CreateDBCache();
            return ret;
        }

        public static int DBFree(IntPtr dbHandle)
        {
            return ZKFPM_ClearDBCache(dbHandle);
        }


        public static int DBSetParameter(IntPtr dbHandle, int code, int value)
        {
            return ZKFPM_DBSetParameter(dbHandle, code, value);
        }


        public static int DBGetParameter(IntPtr dbHandle, int code, ref int value)
        {
            return ZKFPM_DBGetParameter(dbHandle, code, ref value);
        }


        public static int DBMerge(IntPtr dbHandle, byte[] temp1, byte[] temp2, byte[] temp3, byte[] regTemp, ref int regTempLen)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            regTempLen = regTemp.Length;
            int ret = ZKFPM_GenRegTemplate(dbHandle, temp1,
                temp2,
                temp3,
                regTemp, ref regTempLen);
            return ret;
        }


        public static int DBAdd(IntPtr dbHandle, int fid, byte[] regTemp)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            int ret = ZKFPM_AddRegTemplateToDBCache(dbHandle, (uint)fid, regTemp, (uint)regTemp.Length);
            return ret;
        }


        public static int DBDel(IntPtr dbHandle, int fid)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            int ret = ZKFPM_DelRegTemplateFromDBCache(dbHandle, (uint)fid);
            return ret;
        }


        public static int DBClear(IntPtr dbHandle)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            int ret = ZKFPM_ClearDBCache(dbHandle);

            return ret;
        }


        public static int DBCount(IntPtr dbHandle)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            int count = 0;
            ZKFPM_GetDBCacheCount(dbHandle, ref count);
            return count;
        }


        public static int DBIdentify(IntPtr dbHandle, byte[] temp, ref int fid, ref int score)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }
            int ret = ZKFPM_Identify(dbHandle, temp, (uint)temp.Length, ref fid, ref score);
            return ret;
        }


        public static int DBMatch(IntPtr dbHandle, byte[] temp1, byte[] temp2)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_INVALID_HANDLE;
            }

            int ret = ZKFPM_MatchFinger(dbHandle, temp1, (uint)temp1.Length,
                temp2, (uint)temp2.Length);
            return ret;
        }


        public static int ExtractFromImage(IntPtr dbHandle, String FileName, int DPI, byte[] template, ref int size)
        {
            if (IntPtr.Zero == dbHandle)
            {
                return zkfperrdef.ZKFP_ERR_NOT_INIT;
            }
            int ret = ZKFPM_ExtractFromImage(dbHandle, FileName, DPI, template, ref size);
            return ret;
        }


        public static byte[] Base64ToBlob(String base64Str)
        {
            if (base64Str == null || base64Str.Length <= 0 || base64Str.Length % 4 != 0)
            {
                return null;
            }
            byte[] bRet = Convert.FromBase64String(base64Str);
            int realLength = ((bRet[8] << 8) & 0xFF00);
            realLength += bRet[9];
            if (realLength > 2048 || bRet.Length < realLength)
            {
                return null;
            }

            return bRet;
        }


        public static String BlobToBase64(byte[] blob, int nDataLen)
        {
            if (null == blob || blob.Length <= 0 || nDataLen <= 0 || blob.Length < nDataLen)
            {
                return "";
            }
            return Convert.ToBase64String(blob, 0, nDataLen, Base64FormattingOptions.None);
        }

        static public bool ByteArray2Int(byte[] buf, ref int value)
        {
            if (buf.Length < 4)
            {
                return false;
            }
            value = BitConverter.ToInt32(buf, 0);
            return true;
        }

        static public bool Int2ByteArray(int value, byte[] buf)
        {
            if (buf == null) return false;
            if (buf.Length < 4) return false;

            buf[0] = (byte)(value & 0xFF);
            buf[1] = (byte)((value & 0xFF00) >> 8);
            buf[2] = (byte)((value & 0xFF0000) >> 16);
            buf[3] = (byte)((value >> 24) & 0xFF);
            return true;
        }
    }
}
