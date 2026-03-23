#include "dialog.h"
#include "ui_dialog.h"
#include <QByteArray>
#include <QTextCodec>

const int MAX_ENROLL_CNT    =   3;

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
    m_preRegTemplates = new unsigned char*[MAX_ENROLL_CNT];
    m_preRegTemplates[0] = new unsigned char[2048];
    m_preRegTemplates[1] = new unsigned char[2048];
    m_preRegTemplates[2] = new unsigned char[2048];
    m_nDeviceCount = 0;
    m_pRawImage = NULL;
    m_hDevice = NULL;
    m_pTimer = new QTimer;
    connect(m_pTimer, SIGNAL(timeout()), this, SLOT(onCapture()));
}

Dialog::~Dialog()
{
    if (NULL != m_hDevice)
    {
        m_pTimer->stop();
        m_fpSensor.sensorClose(m_hDevice);
        m_hDevice = NULL;
        delete [] m_pRawImage;
        m_pRawImage = NULL;
    }
    delete[] m_preRegTemplates[0];
    delete[] m_preRegTemplates[1];
    delete[] m_preRegTemplates[2];
    delete[] m_preRegTemplates;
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
        ui->textEdit->setText("设备已连接!");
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
        ui->textEdit->setText("设备连接失败!");
        return;
    }
    m_bRegister = false;
    m_nEnrollIndex = 0;

    m_nWidth = m_fpSensor.sensorGetParameter(m_hDevice, 1);
    m_nHeight = m_fpSensor.sensorGetParameter(m_hDevice, 2);
    if (!m_zkfinger.init(m_nWidth, m_nHeight))
    {
        m_fpSensor.sensorClose(m_hDevice);
        m_hDevice = NULL;
        ui->textEdit->setText("初始化算法失败!");
        return;
    }
    if (NULL != m_pRawImage)
    {
        delete [] m_pRawImage;
        m_pRawImage = NULL;
    }
    m_pRawImage = new unsigned char[m_nWidth*m_nHeight];
    // load all template
    {
        if (m_dbRelate.open())
        {
            QVector<PTemplateInfo> templateList;
            m_dbRelate.query(templateList);
            if (templateList.size() > 0)
            {
                for (int i=0;i<templateList.size();i++)
                {
                    PTemplateInfo pTemplateInfo = templateList.at(i);
                    QByteArray tempArray = QByteArray::fromBase64(pTemplateInfo->szTemplate);
                    m_zkfinger.dbAdd(pTemplateInfo->id, tempArray.size(), (unsigned char*)tempArray.data());
                    delete pTemplateInfo;
                }
                templateList.clear();
            }
        }
    }
    ui->textEdit->setText("连接成功!");
    m_pTimer->start(100);
}

void Dialog::on_pushButton_5_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未连接!");
        return;
    }
    m_pTimer->stop();
    m_fpSensor.sensorClose(m_hDevice);
    m_zkfinger.free();
    m_hDevice = NULL;
    delete [] m_pRawImage;
    m_pRawImage = NULL;
    ui->textEdit->setText("断开连接成功!");
}

void Dialog::on_pushButton_3_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未连接!");
        return;
    }
    if (m_bRegister)
    {
        return;
    }
    int fingerID = ui->lineEdit->text().toInt();
    if (fingerID <= 0)
    {
        ui->textEdit->setText("无效指纹ID,ID必须>0!");
        return;
    }
    if (m_dbRelate.open() && m_dbRelate.isExist(fingerID))
    {
        ui->textEdit->setText("当前ID已经登记!");
        return;
    }
    m_nFingerID = fingerID;
    m_bRegister = true;
    m_nEnrollIndex = 0;
    ui->textEdit->setText("请按压同一手指3次!");
}

void Dialog::on_pushButton_4_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未连接!");
        return;
    }
    int fingerID = ui->lineEdit->text().toInt();
    if (fingerID <= 0)
    {
        ui->textEdit->setText("无效指纹ID,ID必须>0!");
        return;
    }
    if (m_dbRelate.open() && !m_dbRelate.isExist(fingerID))
    {
        ui->textEdit->setText("当前ID未登记!");
        return;
    }
    m_zkfinger.dbDel(fingerID);
    if (m_dbRelate.open())
    {
        m_dbRelate.del(fingerID);
    }
    ui->textEdit->setText("删除完成!");
}

void Dialog::on_pushButton_6_clicked()
{
    if (NULL == m_hDevice)
    {
        ui->textEdit->setText("设备未连接!");
        return;
    }
    m_zkfinger.dbClear();
    if (m_dbRelate.open())
    {
        m_dbRelate.clear();
    }
    ui->textEdit->setText("清空完成!");
}

void Dialog::showFpImage(unsigned char* pImgBuf, int width, int height)
{
    QImage *fpImg = new QImage(pImgBuf, width, height, QImage::Format_Indexed8);
    QVector<QRgb> grayTable;
    for(int i = 0; i < 256; i++)
        grayTable.push_back(qRgb(i,i,i));
    fpImg->setColorTable(grayTable);

    //QImage* fpImg = new QImage(pImgBuf, width, height,QImage::Format_Grayscale8);
    QPixmap pixMap = QPixmap::fromImage(*fpImg);
    int nLabelwith = ui->label_2->width();
    int nLabelheight = ui->label_2->height();
    QPixmap fitpixmap = pixMap.scaled(nLabelwith, nLabelheight, Qt::KeepAspectRatio, Qt::SmoothTransformation);  // 按比例缩放
    ui->label_2->setPixmap(fitpixmap);
    if(NULL != fpImg)
    {
        delete fpImg;
        fpImg = NULL;
    }
}


void Dialog::onCapture()
{
    int ret = m_fpSensor.sensorCapture(m_hDevice, m_pRawImage, m_nWidth*m_nHeight);
    if (ret > 0)
    {
        showFpImage(m_pRawImage, m_nWidth, m_nHeight);
        unsigned char szTemplate[2048] = {0x0};
        int nTemplateLen = m_zkfinger.extract2(m_pRawImage, m_nWidth, m_nHeight, szTemplate, 2048);
        if (nTemplateLen <= 0)
        {
            return;
        }
        if (m_bRegister)
        {
            doRegister(szTemplate, nTemplateLen);
        }
        else
        {
            doIdentify(szTemplate, nTemplateLen);
        }

    }
}

void Dialog::doRegister(unsigned char* pTemplate, int len)
{
    int retVal = 0;
    int nScore = 0;
    int nFingerID = 0;
    retVal = m_zkfinger.dbIdentify(pTemplate, &nFingerID, &nScore);
    if (retVal > 0)
    {
        ui->textEdit->setText("登记失败，当前手指已登记！");
        m_nEnrollIndex = 0;
        m_bRegister = false;
        return;
    }
    if (m_nEnrollIndex > 0)
    {
        retVal = m_zkfinger.verify(m_preRegTemplates[m_nEnrollIndex-1], pTemplate);
        if (retVal < 50)
        {
            ui->textEdit->setText("登记失败，请按压同一个手指.");
            m_nEnrollIndex = 0;
            m_bRegister = false;
            return;
        }
    }
    memcpy(m_preRegTemplates[m_nEnrollIndex++], pTemplate, len);
    if (m_nEnrollIndex == MAX_ENROLL_CNT)
    {
        m_nEnrollIndex = 0;
        m_bRegister = false;
        unsigned char szRegTemplate[2048] = {0x0};
        int nRegTemplateLength = m_zkfinger.genRegTemplate(m_preRegTemplates, 3, szRegTemplate);
        if (nRegTemplateLength > 0)
        {
            retVal = m_zkfinger.dbAdd(m_nFingerID, nRegTemplateLength, szRegTemplate);
            if (retVal > 0)
            {
                if (m_dbRelate.open())
                {
                    QByteArray ba((char*)szRegTemplate, nRegTemplateLength);
                    QString strTemplate = ba.toBase64();
                    m_dbRelate.add(m_nFingerID, strTemplate);
                }
                QString qsResult;
                qsResult = QString("登记成功，指纹ID:%1").arg(m_nFingerID);
                m_nFingerID++;
                ui->textEdit->setText(qsResult);
            }
            else {
                QString qsResult = QString("添加指纹失败，错误代码 = %1").arg(retVal);
                ui->textEdit->setText(qsResult);
            }
        }
        else
        {
            QString qsResult = QString("生成登记模板失败，错误代码 = %1").arg(nRegTemplateLength);
            ui->textEdit->setText(qsResult);
        }

        m_bRegister = false;
    }
    else
    {
        QString qsResult = QString("您还需要按压%1次手指.").arg(MAX_ENROLL_CNT-m_nEnrollIndex);
        ui->textEdit->setText(qsResult);
    }
}


void Dialog::doIdentify(unsigned char* pTemplate, int len)
{
    int nScore = 0;
    int nFingerID = 0;
    int ret = m_zkfinger.dbIdentify(pTemplate, &nFingerID, &nScore);
    if (ret > 0)
    {
        QString qsResult = QString("识别成功，指纹id=%1, 分数=%2").arg(nFingerID).arg(nScore);
        ui->textEdit->setText(qsResult);
    }
    else
    {
        QString qsResult = QString("识别失败");
        ui->textEdit->setText(qsResult);
    }
}
