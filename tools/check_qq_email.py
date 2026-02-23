#!/usr/bin/env python3
"""
QQ邮箱邮件读取脚本
用于定时检查重要邮件并发送提醒
"""

import imaplib
import email
from email.header import decode_header
import os
import json
from datetime import datetime, timedelta
import subprocess  # <--- 新增：用于调用 OpenClaw 的终端命令

# QQ邮箱IMAP配置
IMAP_SERVER = "imap.qq.com"
IMAP_PORT = 993

# 从环境变量读取账号密码（安全做法）
EMAIL_ACCOUNT = os.getenv("QQ_EMAIL", "your_qq@qq.com")
EMAIL_PASSWORD = os.getenv("QQ_EMAIL_PASSWORD", "your_auth_code")  # 不是QQ密码，是授权码

def decode_str(s):
    """解码邮件主题/发件人"""
    value, charset = decode_header(s)[0]
    if isinstance(value, bytes):
        value = value.decode(charset or 'utf-8')
    return value

def get_email_content(msg):
    """获取邮件正文"""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                try:
                    return part.get_payload(decode=True).decode('utf-8')
                except:
                    return part.get_payload(decode=True).decode('gbk', errors='ignore')
    else:
        try:
            return msg.get_payload(decode=True).decode('utf-8')
        except:
            return msg.get_payload(decode=True).decode('gbk', errors='ignore')
    return ""

def check_qq_email():
    """检查QQ邮箱未读邮件"""
    try:
        # 连接IMAP服务器
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(EMAIL_ACCOUNT, EMAIL_PASSWORD)
        mail.select("inbox")
        
        # 搜索今天的重要邮件
        today = datetime.now().strftime("%d-%b-%Y")
        # 搜索未读邮件（UNSEEN）或今天的邮件
        status, messages = mail.search(None, '(UNSEEN)')
        
        email_list = []
        if status == 'OK' and messages[0]:
            email_ids = messages[0].split()[-10:]  # 只取最近10封
            
            for e_id in email_ids:
                status, msg_data = mail.fetch(e_id, '(RFC822)')
                if status == 'OK':
                    msg = email.message_from_bytes(msg_data[0][1])
                    
                    # 解析邮件信息
                    subject = decode_str(msg["Subject"]) if msg["Subject"] else "无主题"
                    sender = decode_str(msg["From"]) if msg["From"] else "未知发件人"
                    date = msg["Date"]
                    
                    # 判断是否为重要邮件（可自定义规则）
                    important_keywords = ["紧急", "重要", "会议", "审批", "投标", "合同", "领导"]
                    is_important = any(kw in subject for kw in important_keywords)
                    
                    email_info = {
                        "id": e_id.decode(),
                        "subject": subject,
                        "sender": sender,
                        "date": date,
                        "important": is_important
                    }
                    email_list.append(email_info)
        
        mail.logout()
        return email_list
        
    except Exception as e:
        return [{"error": str(e)}]

def generate_reminder_message(emails):
    """生成提醒消息"""
    if not emails:
        return "📧 今日暂无重要邮件"
    
    if "error" in emails[0]:
        return f"❌ 邮箱检查失败: {emails[0]['error']}"
    
    important_emails = [e for e in emails if e.get("important")]
    
    if not important_emails:
        return f"📧 今日有{len(emails)}封未读邮件，暂无重要事项"
    
    message = f"📧 今日重要邮件提醒（共{len(important_emails)}封）\n\n"
    for i, email in enumerate(important_emails[:5], 1):  # 只显示前5封
        message += f"{i}. 📨 {email['subject']}\n"
        message += f"   发件人: {email['sender']}\n"
        message += f"   时间: {email['date']}\n\n"
    
    return message

if __name__ == "__main__":
    emails = check_qq_email()
    message = generate_reminder_message(emails)
    print(message)
    
    # 保存结果供后续使用
    with open("/tmp/email_check_result.txt", "w", encoding="utf-8") as f:
        f.write(message)

    # --- 终极修改版：直接调用 Telegram 官方接口推送 ---
    import urllib.request
    import urllib.parse
    
    TELEGRAM_TOKEN = "7831226167:AAHDSeKG0piATuuth4eeyXgZSZnuXYNrBQ0"
    CHAT_ID = "8347292181" # 您的专属 Telegram ID
    
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({'chat_id': CHAT_ID, 'text': message}).encode('utf-8')
    
    try:
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as response:
            print("✅ 成功推送到 Telegram！去手机上看看吧！")
    except Exception as e:
        print(f"❌ 推送失败: {e}")