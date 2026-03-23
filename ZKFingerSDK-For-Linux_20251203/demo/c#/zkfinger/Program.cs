// See https://aka.ms/new-console-template for more information
using libzkfpcsharp;
using SixLabors.ImageSharp;
using SixLabors.ImageSharp.Formats.Tga;
int ret = zkfp2.Init();
if (0 != ret)
{
    Console.WriteLine("init failed, ret=" + ret + "\n");
    return;
}
int devCount = zkfp2.GetDeviceCount();
if (0 == devCount)
{
    Console.WriteLine("no device found\n");
    zkfp2.Terminate();
    return;
}

IntPtr devHandle = zkfp2.OpenDevice(0);
if (IntPtr.Zero == devHandle)
{
    Console.WriteLine("open device failed\n");
    zkfp2.Terminate();
    return;
}
IntPtr dbHandle = zkfp2.DBInit();
if (IntPtr.Zero == dbHandle)
{
    Console.WriteLine("db init failed\n");
    zkfp2.CloseDevice(devHandle);
    zkfp2.Terminate();
    return;
}
int fingerId = 1;
byte[] paramVale = new byte[4];
int cbParamValue = 4;
zkfp2.GetParameters(devHandle, 1, paramVale, ref cbParamValue);
int width = 0;
zkfp2.ByteArray2Int(paramVale, ref width);
Console.WriteLine("width=" + width);
cbParamValue = 4;
zkfp2.GetParameters(devHandle, 2, paramVale, ref cbParamValue);
int height = 0;
zkfp2.ByteArray2Int(paramVale, ref height);
Console.WriteLine("height=" + height);

while(true)
{
    Console.WriteLine("===================================");
    Console.WriteLine("r(R). register");
    Console.WriteLine("i(I). identify");
    Console.WriteLine("v(V). verify");
    Console.WriteLine("e(E). exit");
    Console.WriteLine("===================================");
    char cmd = Console.ReadKey().KeyChar;
    Console.WriteLine();
    switch(cmd)
    {
        case (char)'r':
        case (char)'R':
        {
            doRegister(devHandle, dbHandle);
            break;
        }
        case (char)'i':
        case (char)'I':
        {
            doIdentify(devHandle, dbHandle);
            break;
        }
        case (char)'v':
        case (char)'V':
        {
            doVerify(devHandle, dbHandle);
            break;
        }
        case (char)'e':
        case (char)'E':
        {
            goto exit_program;
        }
        default:
        {
            Console.WriteLine("invalid command");
            break;
        }
    }
}
exit_program:
zkfp2.CloseDevice(devHandle);
zkfp2.Terminate();

void doRegister(IntPtr deviceHandle, IntPtr dbHandle){
    byte[] rawImage = new byte[width * height];
    byte[] fpTemplate = new byte[2048];
    byte[][] preRegTemplates = new byte[3][];
    preRegTemplates[0] = new byte[2048];
    preRegTemplates[1] = new byte[2048];
    preRegTemplates[2] = new byte[2048];
    int enrollIndex = 0;
    int cbFpTemplate = 2048;
    Console.WriteLine("Please press finger 3 times...");
    while(enrollIndex < 3)
    {
        Thread.Sleep(100);
        int ret = zkfp2.AcquireFingerprint(deviceHandle, rawImage, fpTemplate, ref cbFpTemplate);
        if (0 == ret)
        {
            saveImage(rawImage, width, height, "fingerprint.jpg");
            Console.WriteLine("capture success, times=" + (enrollIndex + 1) + "template size=" + cbFpTemplate);
            if (enrollIndex > 0){
                ret = zkfp2.DBMatch(dbHandle, fpTemplate, preRegTemplates[enrollIndex-1]);
                if (ret <= 0)
                {
                    Console.WriteLine("Finger not match, enroll failed, ret=" + ret);
                    return;
                }
            }
            Array.Copy(fpTemplate, preRegTemplates[enrollIndex], cbFpTemplate);
            enrollIndex++;
            if (enrollIndex == 3)
            {
               cbFpTemplate  =2048;
               ret = zkfp2.DBMerge(dbHandle, preRegTemplates[0], preRegTemplates[1], preRegTemplates[2], fpTemplate, ref cbFpTemplate);
               if (0 != ret)
               {
                    Console.WriteLine("Merge failed, enroll failed.");
                    return;
               }
               ret = zkfp2.DBAdd(dbHandle, fingerId, fpTemplate);
               if (0 != ret)
               {
                    Console.WriteLine("Add failed, enroll failed.");
                    return;
               }
               Console.WriteLine("Enroll success, fingerId=" + fingerId);
               fingerId++;
               return;
            }
        }
    }
    
}

void doIdentify(IntPtr deviceHandle, IntPtr dbHandle){
    byte[] rawImage = new byte[width * height];
    byte[] fpTemplate = new byte[2048];
    int cbFpTemplate = 2048;
    Console.WriteLine("Please press finger...");
    while(true)
    {
        Thread.Sleep(100);
        cbFpTemplate = 2048;
        int ret = zkfp2.AcquireFingerprint(deviceHandle, rawImage, fpTemplate, ref cbFpTemplate);
        if (0 == ret)
        {
            saveImage(rawImage, width, height, "fingerprint.jpg");
            int fid = 0;
            int score = 0;
            ret = zkfp2.DBIdentify(dbHandle, fpTemplate, ref fid, ref score);
            if (0 == ret)
            {
                Console.WriteLine("Identify success, fid: " + fid + ", score: " + score);
            }
            else
            {
                Console.WriteLine("Identify failed, error code: " + ret);
            }
            return;
        }
    }
}

void doVerify(IntPtr deviceHandle, IntPtr dbHandle){
     byte[] rawImage = new byte[width * height];
    byte[][] verTemplates = new byte[2][];
    verTemplates[0] = new byte[2048];
    verTemplates[1] = new byte[2048];
    int captureIndex = 0;
    int cbFpTemplate = 2048;
    Console.WriteLine("Please press finger 2 times...");
    while(captureIndex < 2)
    {
        Thread.Sleep(100);
        cbFpTemplate = 2048;
        int ret = zkfp2.AcquireFingerprint(deviceHandle, rawImage, verTemplates[captureIndex], ref cbFpTemplate);
        if (0 == ret)
        {
            saveImage(rawImage, width, height, "fingerprint.jpg");
            Console.WriteLine("times=" + captureIndex +1);
            captureIndex++;
            if (captureIndex == 2)
            {
                ret = zkfp2.DBMatch(dbHandle, verTemplates[0], verTemplates[1]);
                if (0 < ret)
                {
                    Console.WriteLine("Verify success, score: " + ret);
                }
                else
                {
                    Console.WriteLine("Verify failed, error code: " + ret);
                }
                return;
            }
        }
    }
}

void saveImage(byte[] rawImage, int width, int height, string fileName)
{
    Image image = Image.LoadPixelData<SixLabors.ImageSharp.PixelFormats.L8>(rawImage, width, height);
    image.Save(fileName);
}