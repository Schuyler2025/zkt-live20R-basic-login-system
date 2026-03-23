#ifndef DIALOG_H
#define DIALOG_H

#include <QDialog>
#include <QTimer>
#include <fpsensor.h>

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
private slots:
    void on_pushButton_clicked();

    void on_pushButton_2_clicked();

    void on_pushButton_3_clicked();

    void onCapture();

    void on_pushButton_6_clicked();

    void on_pushButton_5_clicked();

    void on_pushButton_4_clicked();

    void on_checkBox_stateChanged(int arg1);

private:
    Ui::Dialog *ui;
    FPSensor m_fpSensor;
    TXUSBDevice m_deviceList[16];
    int m_nDeviceCount;
    void* m_hDevice;
    int m_nWidth;
    int m_nHeight;
    unsigned char* m_pRawBuffer;
    QTimer* m_pTimer;
    bool m_bDetectMode;
};
#endif // DIALOG_H
