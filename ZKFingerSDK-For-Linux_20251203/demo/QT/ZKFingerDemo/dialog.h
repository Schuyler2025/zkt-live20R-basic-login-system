#ifndef DIALOG_H
#define DIALOG_H

#include <QDialog>
#include <QTimer>
#include "fpsensor.h"
#include "zkfinger10.h"
#include <dbrelate.h>

QT_BEGIN_NAMESPACE
namespace Ui { class Dialog; }
QT_END_NAMESPACE

class Dialog : public QDialog
{
    Q_OBJECT

public:
    Dialog(QWidget *parent = NULL);
    ~Dialog();
    void showFpImage(unsigned char* pImgBuf, int width, int height);
    void doIdentify(unsigned char* pTemplate, int len);
    void doRegister(unsigned char* pTemplate, int len);
private slots:
    void on_pushButton_clicked();

    void on_pushButton_2_clicked();

    void on_pushButton_5_clicked();

    void on_pushButton_3_clicked();

    void on_pushButton_4_clicked();

    void on_pushButton_6_clicked();

    void onCapture();

private:
    Ui::Dialog *ui;
    FPSensor m_fpSensor;
    ZKFinger10 m_zkfinger;
    DBRelate m_dbRelate;
    void* m_hDevice = NULL;
    void* m_hZKFinger = NULL;
    TXUSBDevice m_deviceList[16];
    int m_nDeviceCount;
    int m_nWidth = 0;
    int m_nHeight = 0;
    unsigned char* m_pRawImage = NULL;
    int m_nFingerID = 1;
    bool m_bRegister = false;
    int m_nEnrollIndex = 0;
    unsigned char** m_preRegTemplates = NULL;
    QTimer* m_pTimer;
};
#endif // DIALOG_H
