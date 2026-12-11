# Lord Free Config

فقط کانفیگ‌های عمومی‌ای منتشر می‌شوند که جمع‌آوری‌کننده ربات اتصال واقعی آن‌ها را با موفقیت تست کرده است. فهرست شامل حداکثر ۵۰۰ کانفیگِ ۲۴ ساعت اخیر است. تأخیر ثبت‌شده از سرور ربات اندازه‌گیری می‌شود؛ Lord می‌تواند دوباره از اینترنت گوشی تست بگیرد.

- [فهرست JSON مخصوص Lord](https://raw.githubusercontent.com/mahxray/Free-Config/main/feed.json)
- [کانفیگ‌های متنی](https://raw.githubusercontent.com/mahxray/Free-Config/main/configs.txt)
- [ساب Base64](https://raw.githubusercontent.com/mahxray/Free-Config/main/base64.txt)
- [وضعیت فهرست](https://raw.githubusercontent.com/mahxray/Free-Config/main/status.json)

این آدرس‌ها ثابت‌اند و محتوایشان به‌روز می‌شود. GitHub Actions حدود هر پنج دقیقه فهرست تست‌شده را از ربات دریافت می‌کند؛ اجرای زمان‌بندی و کش Raw ممکن است تأخیر داشته باشند. اجرای دستی از Actions → Update Lord tested configs → Run workflow هم ممکن است.

اگر دریافت یا اعتبارسنجی ناموفق باشد، فهرست قبلی جایگزین نمی‌شود. کانفیگ بدون شناسه معتبر، زمان تست معتبر یا نتیجه تأخیر معتبر منتشر نمی‌شود. فایل‌ها فقط داده‌های عمومی جمع‌آوری‌شده را دارند؛ لینک‌های شخصی و کلید ویرایش آن‌ها روی بک‌اند ربات می‌مانند. خواندن این فایل‌ها در اپ نیازی به توکن گیت‌هاب ندارد.

```bash
python -m unittest discover -s tests -q
python publish.py
```
