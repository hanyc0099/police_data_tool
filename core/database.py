"""
SQLite数据库模块
"""
import sqlite3
import pandas as pd
from typing import List, Dict, Any, Optional
import os


class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = "police_data.db"):
        """
        初始化数据库连接
        
        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
        self.init_tables()
    
    def connect(self):
        """建立数据库连接"""
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
        except Exception as e:
            raise Exception(f"数据库连接失败: {str(e)}")
    
    def close(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
    
    def init_tables(self):
        """初始化数据表"""
        try:
            # 案件信息表
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS case_info (
                    case_id TEXT PRIMARY KEY,
                    case_name TEXT,
                    case_type TEXT,
                    report_date DATE,
                    occurrence_date DATE,
                    location TEXT,
                    status TEXT,
                    handler TEXT,
                    description TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # 涉案人员表
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS person_info (
                    person_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    case_id TEXT,
                    name TEXT,
                    gender TEXT,
                    id_number TEXT,
                    phone TEXT,
                    role TEXT,
                    address TEXT
                )
            """)
            
            # 警情记录表
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS alarm_record (
                    alarm_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    alarm_time DATETIME,
                    alarm_type TEXT,
                    alarm_source TEXT,
                    location TEXT,
                    content TEXT,
                    handler TEXT,
                    result TEXT
                )
            """)
            
            # 操作日志表
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS operation_log (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    operation_time DATETIME DEFAULT CURRENT_TIMESTAMP,
                    operation_type TEXT,
                    operation_detail TEXT,
                    user_info TEXT,
                    result TEXT
                )
            """)
            
            self.conn.commit()
        except Exception as e:
            raise Exception(f"初始化数据表失败: {str(e)}")
    
    def df_to_sql(self, df: pd.DataFrame, table_name: str, 
                  if_exists: str = 'replace') -> bool:
        """
        将DataFrame写入数据库
        
        Args:
            df: 数据框
            table_name: 表名
            if_exists: 如果表存在如何处理 ('fail', 'replace', 'append')
            
        Returns:
            是否成功
        """
        try:
            df.to_sql(table_name, self.conn, if_exists=if_exists, index=False)
            self.log_operation("数据导入", f"将数据导入表 {table_name}，共 {len(df)} 条记录")
            return True
        except Exception as e:
            raise Exception(f"写入数据库失败: {str(e)}")
    
    def sql_to_df(self, query_or_table: str) -> pd.DataFrame:
        """
        从数据库读取数据到DataFrame
        
        Args:
            query_or_table: SQL查询语句或表名
            
        Returns:
            数据框
        """
        try:
            # 判断是表名还是SQL语句
            if query_or_table.strip().upper().startswith('SELECT'):
                query = query_or_table
            else:
                query = f"SELECT * FROM {query_or_table}"
            
            df = pd.read_sql_query(query, self.conn)
            return df
        except Exception as e:
            raise Exception(f"读取数据库失败: {str(e)}")
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """
        执行SQL查询
        
        Args:
            query: SQL语句
            params: 参数
            
        Returns:
            查询结果列表
        """
        try:
            self.cursor.execute(query, params)
            rows = self.cursor.fetchall()
            return [dict(row) for row in rows]
        except Exception as e:
            raise Exception(f"执行查询失败: {str(e)}")
    
    def execute_sql(self, sql: str, params: tuple = ()) -> bool:
        """
        执行SQL语句
        
        Args:
            sql: SQL语句
            params: 参数
            
        Returns:
            是否成功
        """
        try:
            self.cursor.execute(sql, params)
            self.conn.commit()
            return True
        except Exception as e:
            self.conn.rollback()
            raise Exception(f"执行SQL失败: {str(e)}")
    
    def get_tables(self) -> List[str]:
        """
        获取所有表名
        
        Returns:
            表名列表
        """
        try:
            self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in self.cursor.fetchall()]
            return tables
        except Exception as e:
            raise Exception(f"获取表列表失败: {str(e)}")
    
    def get_table_schema(self, table_name: str) -> List[Dict]:
        """
        获取表结构
        
        Args:
            table_name: 表名
            
        Returns:
            字段信息列表
        """
        try:
            self.cursor.execute(f"PRAGMA table_info({table_name})")
            columns = self.cursor.fetchall()
            return [
                {
                    'name': col[1],
                    'type': col[2],
                    'notnull': col[3],
                    'default': col[4],
                    'pk': col[5]
                }
                for col in columns
            ]
        except Exception as e:
            raise Exception(f"获取表结构失败: {str(e)}")
    
    def log_operation(self, operation_type: str, detail: str, 
                     user_info: str = "系统用户", result: str = "成功"):
        """
        记录操作日志
        
        Args:
            operation_type: 操作类型
            detail: 操作详情
            user_info: 用户信息
            result: 操作结果
        """
        try:
            self.cursor.execute("""
                INSERT INTO operation_log (operation_type, operation_detail, user_info, result)
                VALUES (?, ?, ?, ?)
            """, (operation_type, detail, user_info, result))
            self.conn.commit()
        except Exception as e:
            print(f"记录日志失败: {str(e)}")
    
    def get_logs(self, limit: int = 100) -> pd.DataFrame:
        """
        获取操作日志
        
        Args:
            limit: 返回记录数限制
            
        Returns:
            日志数据框
        """
        try:
            query = f"""
                SELECT * FROM operation_log 
                ORDER BY operation_time DESC 
                LIMIT {limit}
            """
            df = pd.read_sql_query(query, self.conn)
            return df
        except Exception as e:
            raise Exception(f"获取日志失败: {str(e)}")
    
    def get_operation_logs(self, limit: int = 100) -> pd.DataFrame:
        """
        获取操作日志（别名方法，兼容测试脚本）
        
        Args:
            limit: 返回记录数限制
            
        Returns:
            日志数据框
        """
        return self.get_logs(limit)
    
    def clear_logs(self) -> bool:
        """清空日志"""
        try:
            self.cursor.execute("DELETE FROM operation_log")
            self.conn.commit()
            return True
        except Exception as e:
            raise Exception(f"清空日志失败: {str(e)}")
    
    def delete_table(self, table_name: str) -> bool:
        """
        删除表
        
        Args:
            table_name: 表名
            
        Returns:
            是否成功
        """
        try:
            self.cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
            self.conn.commit()
            self.log_operation("删除表", f"删除表 {table_name}")
            return True
        except Exception as e:
            raise Exception(f"删除表失败: {str(e)}")


# 测试代码
if __name__ == "__main__":
    # 测试数据库功能
    db = DatabaseManager("test.db")
    
    # 测试数据
    test_data = pd.DataFrame({
        'case_id': ['A001', 'A002'],
        'case_name': ['测试案件1', '测试案件2'],
        'case_type': ['刑事案件', '治安案件'],
        'handler': ['张警官', '李警官']
    })
    
    # 写入测试
    db.df_to_sql(test_data, "test_cases", "replace")
    print("✓ 写入数据成功")
    
    # 读取测试
    df = db.sql_to_df("test_cases")
    print("✓ 读取数据成功")
    print(df)
    
    # 获取日志
    logs = db.get_logs()
    print("\n✓ 操作日志:")
    print(logs)
    
    db.close()
    print("\n✓ 所有测试通过！")
