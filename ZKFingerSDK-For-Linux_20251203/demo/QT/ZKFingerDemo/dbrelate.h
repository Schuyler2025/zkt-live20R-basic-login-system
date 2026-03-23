#ifndef DBRELATE_H
#define DBRELATE_H
#include <QString>
#include <QVector>
#include "sqlite3.h"

typedef struct _TemplateInfo
{
    int id;
    char szTemplate[2048];
}TTemplateInfo, *PTemplateInfo;

class DBRelate
{
public:
    DBRelate();
    ~DBRelate();

    bool open();
    void close();

    bool add(int id, QString strTemplate);
    bool del(int id);
    bool clear();
    bool isExist(int id);
    int query(QVector<PTemplateInfo> &templateList);

private:
    sqlite3 *m_db;
};

#endif // DBRELATE_H
