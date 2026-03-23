package com.zkteco.biometric;
/**
* the algorithm of fingerprint 10.0
* @author Bruce
*
*/
public class ZKFPService {


         public final static int  LOG_VERBOSE  = 2;
         public final static int  LOG_DEBUG    = 3;
         public final static int  LOG_INFO     = 4;
         public final static int  LOG_WARN     = 5;
         public final static int  LOG_ERROR    = 6;
         public final static int  LOG_ASSERT   = 7;

         public final static int  LOG_TYPE_CONSOLE	=1;	//console(android logcat)
         public final static int  LOG_TYPE_FILE         =2;
         public final static int  LOG_TYPE_DBGVIEW	=3;	//windows only





	static {
        System.loadLibrary("zkfp");
        }
        static public native int Initialize();

	static public native int Finalize();

	static public native int GetDeviceCount();		

	static public native long OpenDevice(int index);

	static public native int CloseDevice(long handle);

	static public native int GetCapParams(long handle,int[]a,int[]b);

	static public native int SetParameter(long handle,int a,byte[]b,int c);

	static public native int GetParameter(long handle,int a,byte[]b,int[] c);	

        static public native int AcquireTemplate(long hanle,byte[]a,byte[]b,int[] c);

        static public native int AcquireImage(long hanle,byte[]a);


	static public native int GenRegFPTemplate(byte[]q,byte[]b,byte[]c,byte[]d,int[]e);		


	static public native long DBInit();		

	static public native int DBFree(long hanle);			

	static public native int DBAdd(int a,byte[]b);		

	static public native int DBDel(int a);		

	static public native int DBClear();			

	static public native int DBCount();	


	public static native int VerifyFPByID(int a,byte[]b);		

	public static native int MatchFP(byte[]a,byte[]b);		

	public static native int IdentifyFP(byte[]a,int[]b,int[]c);	

	public static native String BlobToBase64(byte[]a,int b);			

	public static native int Base64ToBlob(String a,byte[]b,int c);		

	public static native int DBSetParameter(long hanle,int a,int b);		

        public static native int DBGetParameter(long hanle,int a,int[]b);

        public static native int WriteBitmap(byte[] imageRaw, int Width, int Height,String file);
        public static native int SetLogLevel(int logLevel);
        public static native int ConfigLog(int logLevel,int logType,String fileName);

}

