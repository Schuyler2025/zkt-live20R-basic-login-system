#include "dialog.h"
#include "ui_dialog.h"
#include <QTextCodec>

Dialog::Dialog(QWidget *parent)
    : QDialog(parent)
    , ui(new Ui::Dialog)
{
#if (QT_VERSION <= QT_VERSION_CHECK(5,0,0))
#if _MSC_VER
    QTextCodec *codec = QTextCodec::codecForName("gbk");
#else
    QTextCodec *codec = QTextCodec::codecForName("utf-8");
#endif
    QTextCodec::setCodecForLocale(codec);
    QTextCodec::setCodecForCStrings(codec);
    QTextCodec::setCodecForTr(codec);
#else
    QTextCodec *codec = QTextCodec::codecForName("utf-8");
    QTextCodec::setCodecForLocale(codec);
#endif
    ui->setupUi(this);
    m_nDeviceCount = 0;
    m_pRawBuffer = NULL;
    m_hDevice = NULL;
    m_pTimer = new QTimer;
    m_bDetectMode = true;
    connect(m_pTimer, SIGNAL(timeout()), this, SLOT(onCapture()));
}

Dialog::~Dialog()
{
    if (NULL != m_hDevice)
    {
        m_pTimer->stop();
        m_fpSensor.sensorClose(m_hDevice);
        m_hDevice = NULL;
        delete [] m_pRawBuffer;
        m_pRawBuffer = NULL;
    }
    delete m_pTimer;
    delete ui;
}


void Dialog::on_pushButton_clicked()
{
    m_nDeviceCount = 0;
    ui->comboBox->clear();
    m_nDeviceCount = m_fpSensor.sensorEnmuDevices(m_deviceList, 16);
    if (m_nDeviceCount <= 0)
    {
        ui->textEdit->setText("找不到设备!");
        return;
    }
    for (int i=0;i<m_nDeviceCount;i++) {
        QString itemStr = QString("%1_%2_%3").arg(m_deviceList[i].vid).arg(m_deviceList[i].pid).arg(m_deviceList[i].szSerialNumber);
        ui->comboBox->addItem(itemStr);
    }
}

void Dialog::on_pushButton_2_clicked()
{
    if (NULL != m_hDevice)
    {
        ui->textEdit->setText("设备已打开!");
        return;
    }
    int curSelected = ui->comboBox->currentIndex();
    if (curSelected == -1)
    {
        ui->textEdit->setText("请选择设备!");
        return;
    }
    m_hDevice = m_fpSensor.sensorOpen(&m_deviceList[curSelected]);
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("打开设备失败!");
        return;
    }
    if (!ui->checkBox->isChecked())
    {
        m_fpSensor.sensorSetParameter(m_hDevice, 5, 1);
        m_bDetectMode = false;
    }
    m_nWidth = m_fpSensor.sensorGetParameter(m_hDevice, 1);
    m_nHeight = m_fpSensor.sensorGetParameter(m_hDevice, 2);
    if (NULL != m_pRawBuffer)
    {
        delete [] m_pRawBuffer;
        m_pRawBuffer = NULL;
    }
    m_pRawBuffer = new unsigned char[m_nWidth*m_nHeight];
    ui->textEdit->setText("打开连接成功!");
    m_pTimer->start(100);
}

void Dialog::on_pushButton_3_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未打开!");
        return;
    }
    m_pTimer->stop();
    m_fpSensor.sensorClose(m_hDevice);
    m_hDevice = NULL;
    delete [] m_pRawBuffer;
    m_pRawBuffer = NULL;
    ui->textEdit->setText("关闭设备成功!");
}

void Dialog::showFpImage(unsigned char* pImgBuf, int width, int height)
{
    QImage *fpImg = new QImage(pImgBuf, width, height, QImage::Format_Indexed8);
    QVector<QRgb> grayTable;
    for(int i = 0; i < 256; i++)
        grayTable.push_back(qRgb(i,i,i));
    fpImg->setColorTable(grayTable);

    QPixmap pixMap = QPixmap::fromImage(*fpImg);
    int nLabelwith = ui->label->width();
    int nLabelheight = ui->label->height();
    QPixmap fitpixmap = pixMap.scaled(nLabelwith, nLabelheight, Qt::KeepAspectRatio, Qt::SmoothTransformation);  // 按比例缩放
    ui->label->setPixmap(fitpixmap);
    if(NULL != fpImg)
    {
        delete fpImg;
        fpImg = NULL;
    }
}

void Dialog::onCapture()
{
    int ret = m_fpSensor.sensorCapture(m_hDevice, m_pRawBuffer, m_nWidth*m_nHeight);
    if (ret > 0)
    {
        showFpImage(m_pRawBuffer, m_nWidth, m_nHeight);
    }
}

void Dialog::on_pushButton_6_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未打开!");
        return;
    }
    int ret = m_fpSensor.sensorStatus(m_hDevice);
    QString strText = QString("设备状态:%1").arg(ret);
    ui->textEdit->setText(strText);
}

void Dialog::on_pushButton_5_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未打开!");
        return;
    }
    m_fpSensor.sensorReboot(m_hDevice);
}

void Dialog::on_pushButton_4_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未打开!");
        return;
    }
    char szSerialNumber[64] = {0x0};
    int size = 64;
    m_fpSensor.sensorGetParameterEx(m_hDevice, 1103, szSerialNumber, &size);
    int firmwareVersion = m_fpSensor.sensorGetParameter(m_hDevice, 202);
    QString strText = QString("设备参数:\r\nwidth:%1,height:%2.\r\nserialnumber:%3.\r\nfirmware version:%4.%5")
            .arg(m_nWidth).arg(m_nHeight).arg(szSerialNumber).arg((unsigned char)((firmwareVersion&0xFF00)>>8)).arg((unsigned char)(firmwareVersion&0xFF));
    ui->textEdit->setText(strText);
}

void Dialog::on_checkBox_stateChanged(int arg1)
{
    if (NULL == m_hDevice)
    {
        return;
    }
    if (ui->checkBox->isChecked())
    {
        if (!m_bDetectMode)
        {
            m_fpSensor.sensorSetParameter(m_hDevice, 5, 0);
            m_bDetectMode = true;
        }
    }
    else
    {
        if (m_bDetectMode)
        {
            m_fpSensor.sensorSetParameter(m_hDevice, 5, 1);
            m_bDetectMode = false;
        }
    }
}
