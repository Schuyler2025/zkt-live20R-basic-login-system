#include "dbrelate.h"
#include <stdio.h>

DBRelate::DBRelate()
{
    m_db = NULL;
}

DBRelate::~DBRelate()
{
    if (NULL != m_db)
    {
        sqlite3_close(m_db);
        m_db = NULL;
    }
}

bool DBRelate::open()
{
    if (NULL != m_db)
    {
        return true;
    }
    char *errMsg = NULL;
    int rc = sqlite3_open("zkfinger.db",&m_db);
    if (SQLITE_OK != rc)
    {
        return false;
    }

    std::string sql = "create table if not exists template10(id int primary key, template VARCHAR(3096))";

    rc = sqlite3_exec(m_db,sql.c_str(),0,0,&errMsg);
    if (SQLITE_OK != rc)
    {
        printf("create table failed, errmsg=%s\r\n", errMsg);
        return false;
    }
    return true;
}

void DBRelate::close()
{
    if (NULL != m_db)
    {
        sqlite3_close(m_db);
        m_db = NULL;
    }
}

bool DBRelate::add(int id, QString strTemplate)
{
    char szSql[4096] = {0x0};
    char *errMsg = NULL;
    sprintf(szSql, "insert into template10 values(%d, '%s')", id, strTemplate.toLatin1().data());
    int rc = sqlite3_exec(m_db, szSql,0,0,&errMsg);
    if (SQLITE_OK != rc)
    {
        printf("add failed, errmsg=%s\r\n", errMsg);
        return false;
    }
    return true;
}

bool DBRelate::del(int id)
{
    char szSql[4096] = {0x0};
    char *errMsg = NULL;
    sprintf(szSql, "delete from template10 where id=%d", id);
    int rc = sqlite3_exec(m_db, szSql,0,0,&errMsg);
    if (SQLITE_OK != rc)
    {
        printf("delete failed, errmsg=%s\r\n", errMsg);
        return false;
    }
    return true;
}

bool DBRelate::clear()
{
    char szSql[4096] = {0x0};
    char *errMsg = NULL;
    sprintf(szSql, "delete from template10 where 1");
    int rc = sqlite3_exec(m_db, szSql,0,0,&errMsg);
    if (SQLITE_OK != rc)
    {
        printf("clear failed, errmsg=%s\r\n", errMsg);
        return false;
    }
    return true;
}

bool DBRelate::isExist(int id)
{
    char szSql[4096] = {0x0};
    char *errMsg = NULL;
    sprintf(szSql, "select count(*) from template10 where id=%d", id);
    sqlite3_stmt *pstmt;
    sqlite3_prepare(m_db, szSql, strlen(szSql), &pstmt, NULL);
    sqlite3_step(pstmt);
    int count=sqlite3_column_int(pstmt,0);
    sqlite3_finalize(pstmt);
    return count > 0;
}

static int callback(void *data,int args_num,char **argv,char **argc){
    QVector<PTemplateInfo> *pTemplateList = (QVector<PTemplateInfo>*)data;
    PTemplateInfo pTemplateInfo = new TTemplateInfo;
    memset(pTemplateInfo, 0x0, sizeof(TTemplateInfo));
    pTemplateInfo->id = atoi(argv[0]);
    strcpy(pTemplateInfo->szTemplate, argv[1]);
    pTemplateList->push_back(pTemplateInfo);
   return 0;
}


int DBRelate::query(QVector<PTemplateInfo> &templateList)
{
    char szSql[4096] = {0x0};
    char *errMsg = NULL;
    sprintf(szSql, "select * from template10 where 1");
    int rc = sqlite3_exec(m_db,szSql,callback,(void *)&templateList,&errMsg);
    return templateList.size();
}
