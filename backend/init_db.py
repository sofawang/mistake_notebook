"""
数据库初始化脚本
创建表结构并初始化基础数据
"""
from app.database import engine, SessionLocal, Base
from app.models import User, Subject
from app.utils.security import get_password_hash


def init_db():
    """初始化数据库"""
    print("创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")

    db = SessionLocal()

    try:
        # 初始化科目
        subjects_data = [
            "语文", "数学", "英语", "物理", "化学", "生物",
            "历史", "地理", "政治", "信息技术", "体育"
        ]

        existing_subjects = db.query(Subject).count()
        if existing_subjects == 0:
            print("初始化科目数据...")
            for subject_name in subjects_data:
                subject = Subject(name=subject_name)
                db.add(subject)
            db.commit()
            print(f"已添加 {len(subjects_data)} 个科目")

        # 初始化用户 xuran
        existing_user = db.query(User).filter(User.username == "xuran").first()
        if not existing_user:
            print("创建初始用户 xuran...")
            user = User(
                username="xuran",
                password_hash=get_password_hash("123456"),  # 默认密码
                grade="7年级下学期"
            )
            db.add(user)
            db.commit()
            print("用户 xuran 创建成功，默认密码: 123456")
        else:
            print("用户 xuran 已存在")

        print("\n数据库初始化完成！")
        print("=" * 50)
        print("初始账号信息：")
        print("用户名: xuran")
        print("密码: 123456")
        print("年级: 7年级下学期")
        print("=" * 50)

    except Exception as e:
        print(f"初始化失败: {str(e)}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
