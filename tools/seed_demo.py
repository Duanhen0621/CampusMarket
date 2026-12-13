"""向演示数据库写入一套完整的示例数据。

前置条件：
1. 已配置 backend/.env 中的 DATABASE_URL
2. 已执行 tools/init_demo_db.py 创建数据库和数据表

用法（在 backend 虚拟环境中运行）：
    cd backend
    .venv/bin/python ../tools/seed_demo.py          # 数据库为空时写入
    .venv/bin/python ../tools/seed_demo.py --force  # 清空业务数据后重写
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from PIL import Image, ImageDraw, ImageFont
from sqlalchemy import delete, func, select
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.admin_application import AdminApplication
from app.models.favorite import Favorite
from app.models.item import Item
from app.models.message import Message
from app.models.order import Order
from app.models.report import Report
from app.models.user import User

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
]

USERS = [
    ("20260000", "平台管理员", 2, "13800000000"),
    ("20260001", "阿杰", 1, "13800000001"),
    ("20260002", "小满", 0, "13800000002"),
    ("20260003", None, 1, "13800000003"),
    ("20260004", "小雨", 0, "13800000004"),
    ("20260005", "阿哲", 0, "13800000005"),
    ("20260006", "栗子", 0, "13800000006"),
    ("20260007", "木木", 0, "13800000007"),
    ("20260008", "安然", 0, "13800000008"),
    ("20260009", "子涵", 0, "13800000009"),
]

# key, owner, title, description, type, price, color, subtitle, status, reject_reason
ITEMS = [
    ("bike", "20260002", "九成新山地自行车", "毕业出，可小刀，周末可看车", 1, 150, (64, 120, 190), "山地车 · 九成新", 1, None),
    ("keyboard", "20260004", "机械键盘 87 键", "红轴，手感很好，带原装线", 1, 120, (120, 90, 180), "87 键 · 红轴", 1, None),
    ("math", "20260005", "高等数学教材（第七版）", "上下册，有少量笔记", 1, 20, (70, 150, 110), "教材 · 少量笔记", 1, None),
    ("basketball", "20260006", "篮球（斯伯丁）", "打了几次，气足", 1, 60, (170, 110, 60), "篮球 · 九成新", 1, None),
    ("speaker", "20260007", "小米蓝牙音箱", "音质不错，续航一天", 1, 45, (70, 140, 210), "蓝牙音箱", 1, None),
    ("engbook", "20260008", "考研英语真题（近十年）", "有答案和解析", 1, 25, (90, 160, 110), "考研资料", 1, None),
    ("badminton", "20260009", "尤尼克斯羽毛球拍", "拍线刚换", 1, 90, (70, 150, 140), "运动 · 羽毛球", 1, None),
    ("lamp", "20260002", "护眼台灯", "三档亮度，宿舍可用", 1, 35, (220, 170, 90), "台灯 · 护眼", 1, None),
    ("tennis", "20260004", "网球拍", "新手拍，拍面较大", 1, 80, (160, 120, 70), "运动 · 网球", 1, None),
    ("box", "20260005", "宿舍收纳箱 3 个", "三个一起出", 1, 30, (200, 170, 80), "收纳 · 三个", 1, None),
    ("mouse", "20260006", "罗技鼠标 G102", "用了半年，微动正常", 1, 70, (110, 90, 170), "外设 · 鼠标", 1, None),
    ("band", "20260007", "小米手环", "功能正常，带充电线", 1, 55, (90, 120, 170), "数码 · 手环", 1, None),
    ("fridge", "20260008", "求购：宿舍小冰箱", "预算 100 以内，能制冷即可", 2, None, (60, 160, 190), "求购 · 小冰箱", 1, None),
    ("helmet", "20260009", "求购：自行车头盔", "预算 50 以内", 2, None, (60, 150, 190), "求购 · 头盔", 1, None),
    ("mathcourse", "20260002", "求购：考研数学网课账号", "希望有全程班", 2, None, (60, 120, 180), "求购 · 网课", 1, None),
    ("tent", "20260004", "交换：露营帐篷", "双人帐篷，想换插线板或台灯", 3, None, (220, 140, 70), "交换 · 帐篷", 1, None),
    ("succulent", "20260006", "交换：多肉植物", "想换小盆栽或书", 3, None, (100, 170, 110), "交换 · 绿植", 1, None),
    ("chair", "20260008", "交换：人体工学椅", "想换显示器或台灯", 3, None, (170, 120, 80), "交换 · 椅子", 1, None),
    ("kettle", "20260003", "电热水壶（待审核）", "1.5L，宿舍可用", 1, 40, (130, 135, 145), "待审核示例", 0, None),
    ("earbuds", "20260005", "蓝牙耳机（待审核）", "半入耳式，续航不错", 1, 80, (120, 125, 135), "待审核示例", 0, None),
    ("answers", "20260007", "考试答案代售（违规示例）", "平台禁止发布此类内容", 1, 99, (190, 90, 90), "违规示例", 2, "平台禁止发布考试答案等违规内容"),
    ("essay", "20260009", "代写作业服务（违规示例）", "平台禁止发布此类内容", 1, 50, (190, 90, 90), "违规示例", 2, "平台禁止发布代写等违规服务"),
    ("powerbank", "20260002", "移动电源 20000mAh", "已通过订单完成交易", 1, 50, (90, 120, 170), "已售出示例", 3, None),
    ("phonecase", "20260004", "旧手机壳（已下架）", "通用型号", 1, 5, (150, 140, 130), "已下架示例", 3, None),
]

MESSAGES = [
    ("bike", "20260005", "同学你好，车子还在吗？", 300),
    ("bike", "20260002", "在的，周末可以来看车。", 280),
    ("keyboard", "20260006", "键盘是什么轴？", 260),
    ("keyboard", "20260004", "红轴，手感很好。", 250),
    ("speaker", "20260002", "音质怎么样？", 220),
    ("speaker", "20260007", "低音不错，续航也够用。", 210),
    ("engbook", "20260007", "有答案和解析吗？", 190),
    ("engbook", "20260008", "有的，真题和解析都在。", 180),
    ("lamp", "20260005", "可以调亮度吗？", 160),
    ("lamp", "20260002", "三档亮度，可以调。", 150),
    ("tennis", "20260006", "适合新手吗？", 130),
    ("tennis", "20260004", "适合，拍面比较大。", 120),
    ("badminton", "20260008", "拍线还在吗？", 100),
    ("badminton", "20260009", "在，刚换过。", 90),
    ("fridge", "20260002", "能制冷就可以，预算多少？", 80),
    ("fridge", "20260008", "预算 100 以内都可以。", 75),
    ("tent", "20260005", "帐篷能换插线板吗？", 60),
    ("tent", "20260004", "可以，具体可以聊。", 55),
    ("math", "20260006", "笔记多吗？", 45),
    ("math", "20260005", "不多，重点都标出来了。", 40),
]

FAVORITES = [
    ("20260004", "bike"), ("20260005", "bike"),
    ("20260006", "speaker"), ("20260007", "keyboard"),
    ("20260008", "math"), ("20260009", "lamp"),
    ("20260002", "engbook"), ("20260003", "tennis"),
    ("20260004", "badminton"), ("20260005", "fridge"),
    ("20260006", "tent"), ("20260007", "succulent"),
    ("20260008", "chair"), ("20260009", "box"),
    ("20260002", "mouse"), ("20260003", "band"),
]

# item, buyer, seller, status, days_ago
ORDERS = [
    ("powerbank", "20260008", "20260002", 2, 20),
    ("bike", "20260005", "20260002", 0, 3),
    ("keyboard", "20260006", "20260004", 1, 2),
    ("tennis", "20260007", "20260004", 0, 2),
    ("fridge", "20260008", "20260009", 0, 1),
    ("helmet", "20260009", "20260002", 1, 1),
    ("tent", "20260006", "20260004", 3, 4),
]

# item, days_from_now, place, note
ORDER_MEETINGS = {
    "powerbank": (-20, "教学楼 A 座一层", "交易已完成"),
    "bike": (1, "图书馆东门", "周六下午三点，到了打电话"),
    "keyboard": (2, "一食堂门口", "晚上六点后方便"),
    "tennis": (1, "体育馆门口", "下午四点见"),
    "fridge": (2, "8 号宿舍楼下", "周末上午都可以"),
    "helmet": (1, "图书馆北门", "中午十二点半"),
}

# reporter, target_type, target, reason, status, handler, note, days_ago, handled_days_ago
REPORTS = [
    ("20260004", 1, "answers", "违规内容，建议下架", 0, None, None, 5, None),
    ("20260005", 2, "20260006", "交易沟通中态度不好", 0, None, None, 4, None),
    ("20260006", 1, "keyboard", "实物与描述不符", 0, None, None, 3, None),
    ("20260008", 1, "powerbank", "商品状态异常", 0, None, None, 2, None),
    ("20260007", 1, "answers", "发布违规内容", 1, "20260000", "已核实，商品已驳回", 8, 7),
    ("20260009", 1, "answers", "疑似违规服务", 2, "20260000", "证据不足", 7, 6),
    ("20260002", 2, "20260004", "沟通态度问题", 0, None, None, 1, None),
    ("20260003", 1, "bike", "商品信息不完整", 1, "20260000", "已提醒发布者补充", 6, 5),
]

# user, reason, status, reviewer, note, days_ago, handled_days_ago
APPLICATIONS = [
    ("20260001", "希望协助审核商品并处理举报，每周可在线十小时", 1, "20260000", "同意，先试用两周", 30, 29),
    ("20260003", "熟悉校园二手交易规则，愿意参与平台管理", 1, "20260000", "同意", 25, 24),
    ("20260002", "希望协助审核商品并处理举报，每周可在线十小时", 0, None, None, 2, None),
    ("20260007", "愿意参与平台运营，帮助同学处理交易问题", 0, None, None, 1, None),
    ("20260006", "想成为管理员，帮助同学处理交易问题", 2, "20260000", "先熟悉平台规则，下学期再申请", 10, 9),
    ("20260004", "希望参与商品审核工作", 2, "20260000", "申请理由不够充分", 9, 8),
]


def find_font(size):
    for candidate in FONT_CANDIDATES:
        path = Path(candidate)
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                continue
    return None


def make_image(title, subtitle, color, path):
    width, height = 1000, 750
    top = tuple(min(255, c + 45) for c in color)
    bottom = tuple(max(0, c - 40) for c in color)
    image = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / height
        draw.line(
            [(0, y), (width, y)],
            fill=tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)),
        )
    draw.rounded_rectangle(
        [70, height // 2 - 150, width - 70, height // 2 + 150],
        radius=36,
        fill=(255, 255, 255),
    )
    title_font = find_font(52 if len(title) <= 11 else 42)
    sub_font = find_font(30)
    if title_font is not None:
        bbox = draw.textbbox((0, 0), title, font=title_font)
        draw.text(
            ((width - (bbox[2] - bbox[0])) / 2, height // 2 - 105),
            title,
            font=title_font,
            fill="#1f2329",
        )
        bbox = draw.textbbox((0, 0), subtitle, font=sub_font)
        draw.text(
            ((width - (bbox[2] - bbox[0])) / 2, height // 2 + 30),
            subtitle,
            font=sub_font,
            fill="#6b7280",
        )
    else:
        draw.text(
            (width / 2 - 170, height // 2 - 10),
            "CAMPUS MARKET",
            font=ImageFont.load_default(),
            fill="#1f2329",
        )
    image.save(path, "JPEG", quality=88)


def clear_data(db):
    for model in (
        AdminApplication,
        Report,
        Favorite,
        Message,
        Order,
        Item,
        User,
    ):
        db.execute(delete(model))
    db.commit()
    upload_dir = settings.upload_path
    if upload_dir.exists():
        for path in upload_dir.glob("demo_*.jpg"):
            path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="写入演示数据")
    parser.add_argument("--force", action="store_true", help="清空现有业务数据后重写")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        existing = db.scalar(select(func.count()).select_from(User)) or 0
        if existing and not args.force:
            print("数据库中已有用户数据。")
            print("如需重新生成演示数据，请加 --force（会清空现有业务数据）。")
            return 1

        if args.force:
            print("清空现有演示数据...")
            clear_data(db)

        now = datetime.now()
        upload_dir = settings.upload_path
        upload_dir.mkdir(parents=True, exist_ok=True)

        users = {}
        for index, (student_id, nickname, role, phone) in enumerate(USERS):
            user = User(
                student_id=student_id,
                password=hash_password(student_id),
                nickname=nickname,
                role=role,
                status=1,
                phone=phone,
                created_at=now - timedelta(days=45 - index),
            )
            db.add(user)
            users[student_id] = user
        db.flush()

        items = {}
        for index, spec in enumerate(ITEMS):
            key, owner, title, description, item_type, price, color, subtitle, status, reject_reason = spec
            filename = f"demo_{key}.jpg"
            make_image(title, subtitle, color, upload_dir / filename)
            item = Item(
                user_id=users[owner].id,
                title=title,
                description=description,
                type=item_type,
                price=Decimal(str(price)) if price is not None else None,
                image_urls=json.dumps([f"/uploads/{filename}"], ensure_ascii=False),
                contact_info=f"微信：campus_{owner[-4:]}",
                status=status,
                reject_reason=reject_reason,
                created_at=now - timedelta(days=30 - index),
            )
            db.add(item)
            items[key] = item
        db.flush()

        for key, student_id, content, minutes_ago in MESSAGES:
            db.add(
                Message(
                    item_id=items[key].id,
                    user_id=users[student_id].id,
                    content=content,
                    created_at=now - timedelta(minutes=minutes_ago),
                )
            )

        for student_id, key in FAVORITES:
            db.add(
                Favorite(
                    user_id=users[student_id].id,
                    item_id=items[key].id,
                    created_at=now - timedelta(days=2),
                )
            )

        for key, buyer, seller, order_status, days_ago in ORDERS:
            meeting = ORDER_MEETINGS.get(key)
            db.add(
                Order(
                    item_id=items[key].id,
                    buyer_id=users[buyer].id,
                    seller_id=users[seller].id,
                    status=order_status,
                    meeting_time=(
                        now + timedelta(days=meeting[0]) if meeting else None
                    ),
                    meeting_place=meeting[1] if meeting else None,
                    contact_note=meeting[2] if meeting else None,
                    created_at=now - timedelta(days=days_ago),
                )
            )

        for reporter, target_type, target, reason, report_status, handler, note, days_ago, handled_days_ago in REPORTS:
            target_id = items[target].id if target_type == 1 else users[target].id
            db.add(
                Report(
                    reporter_id=users[reporter].id,
                    target_type=target_type,
                    target_id=target_id,
                    reason=reason,
                    status=report_status,
                    handler_id=users[handler].id if handler else None,
                    handle_note=note,
                    created_at=now - timedelta(days=days_ago),
                    handled_at=(
                        now - timedelta(days=handled_days_ago)
                        if handled_days_ago is not None
                        else None
                    ),
                )
            )

        for student_id, reason, application_status, reviewer, note, days_ago, reviewed_days_ago in APPLICATIONS:
            db.add(
                AdminApplication(
                    user_id=users[student_id].id,
                    reason=reason,
                    status=application_status,
                    reviewer_id=users[reviewer].id if reviewer else None,
                    review_note=note,
                    created_at=now - timedelta(days=days_ago),
                    reviewed_at=(
                        now - timedelta(days=reviewed_days_ago)
                        if reviewed_days_ago is not None
                        else None
                    ),
                )
            )

        db.commit()

        print("演示数据写入完成：")
        print(f"  用户 {len(USERS)}，商品 {len(ITEMS)}，留言 {len(MESSAGES)}，收藏 {len(FAVORITES)}")
        print(f"  订单 {len(ORDERS)}，举报 {len(REPORTS)}，管理员申请 {len(APPLICATIONS)}")
        print()
        print("演示账号（密码均与学号相同）：")
        for student_id, nickname, role, phone in USERS:
            role_name = {0: "学生", 1: "管理员", 2: "超级管理员"}[role]
            print(f"  {student_id}  {nickname or '（无昵称）'}  {role_name}  {phone}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SQLAlchemyError as exc:
        print("数据库操作失败，请先运行 tools/init_demo_db.py 创建数据库和数据表。")
        print(f"错误：{exc}")
        raise SystemExit(1) from exc
