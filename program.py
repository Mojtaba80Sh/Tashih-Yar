import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageOps
import threading

from predict import sum_points, correction

FONT = "Tahoma"

class TasheehYarApp:
    def __init__(self, root):
        self.root = root
        self.root.title("تصحیح یار")
        self.root.geometry("1100x600")

        self.current_mode = "score"  # حالت اولیه: نمره شمار
        self.manual_data = []
        self.manual_index = 1
        self.app_running = True

        self.build_frames()
        self.build_widgets()
        self.show_score_mode()

    def build_frames(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill="both", expand=True)

        self.left_frame = tk.Frame(self.main_frame, bg="#f0f0f0")
        self.left_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        self.right_frame = tk.Frame(self.main_frame)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.image_frame = tk.Frame(self.left_frame, width=400, height=500, bg="#d3d3d3")
        self.image_frame.pack(expand=True)
        self.image_frame.pack_propagate(False)

        self.img_label = tk.Label(self.image_frame, bg="#d3d3d3")
        self.img_label.pack(expand=True)

    def build_widgets(self):
        # دکمه سوییچ حالت پایین وسط سمت راست
        self.toggle_btn = tk.Button(self.root, font=(FONT, 12), command=self.toggle_mode)
        self.toggle_btn.place(relx=0.9, rely=0.95, anchor="center")

    def toggle_mode(self):
        # ذخیره داده ورودی تصحیح اگر در مد manual بودیم
        if self.current_mode == "manual":
            self.save_manual_entry()

        if self.current_mode == "score":
            self.current_mode = "manual"
            self.show_manual_mode()
        else:
            self.current_mode = "score"
            self.show_score_mode()

    def clear_frames(self):
        for widget in self.left_frame.winfo_children():
            if widget != self.image_frame:
                widget.destroy()
        for widget in self.right_frame.winfo_children():
            widget.destroy()

    def show_score_mode(self):
        self.clear_frames()

        if not self.image_frame.winfo_ismapped():
            self.image_frame.pack(expand=True)
        self.img_label.config(image=None)
        self.img_label.image = None

        if hasattr(self, "result_label") and self.result_label.winfo_exists():
            self.result_label.destroy()
        self.result_label = tk.Label(
            self.right_frame,
            text="برای جمع نمرات، عکس خود را بارگذاری کنید",
            wraplength=400,
            justify="right",
            font=(FONT, 18),
            anchor="e"
        )
        self.result_label.pack(pady=20)

        if hasattr(self, "middle_frame") and self.middle_frame.winfo_exists():
            self.middle_frame.destroy()
        self.middle_frame = tk.Frame(self.right_frame)
        self.middle_frame.pack()

        if hasattr(self, "status_label") and self.status_label.winfo_exists():
            self.status_label.destroy()
        self.status_label = tk.Label(
            self.middle_frame,
            text="",
            wraplength=400,
            justify="right",
            font=(FONT, 16),
            anchor="e",
            fg="blue"
        )
        self.status_label.pack(pady=10, anchor="e")

        if hasattr(self, "details_label") and self.details_label.winfo_exists():
            self.details_label.destroy()
        self.details_label = tk.Label(
            self.middle_frame,
            text="",
            wraplength=400,
            justify="right",
            font=(FONT, 14),
            anchor="e"
        )
        self.details_label.pack(pady=10, anchor="e")

        # دکمه آپلود عکس وسط پایین سمت چپ
        if hasattr(self, "upload_btn") and self.upload_btn.winfo_exists():
            if not self.upload_btn.winfo_ismapped():
                self.upload_btn.pack(pady=10)
        else:
            self.upload_btn = tk.Button(self.left_frame, text="آپلود عکس", font=(FONT, 14), command=self.upload_image_score_mode)
            self.upload_btn.pack(pady=10)

        self.toggle_btn.config(text="تصحیح")

    def upload_image_score_mode(self):
        file_path = filedialog.askopenfilename(filetypes=[("تصاویر", "*.jpg *.jpeg *.png")])
        if not file_path:
            return

        # پاک کردن متن راهنما وقتی عکس آپلود شد
        if hasattr(self, "result_label") and self.result_label.winfo_exists():
            self.result_label.destroy()

        image = Image.open(file_path)
        image = ImageOps.exif_transpose(image)

        max_width, max_height = 400, 800
        image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

        tk_img = ImageTk.PhotoImage(image)
        self.img_label.config(image=None)
        self.img_label.image = None
        self.img_label.config(image=tk_img)
        self.img_label.image = tk_img

        threading.Thread(target=self.process_image_score_mode, args=(file_path,), daemon=True).start()

    def process_image_score_mode(self, file_path):
        self.status_label.config(text="⏳ در حال پردازش...")
        self.details_label.config(text="")

        try:
            result = sum_points(file_path)
            result_text = f"جمع نمرات: {sum(result)}\n\n"
            for i, score in enumerate(result, 1):
                result_text += f"سؤال {i}: {score}\n"

            self.status_label.after(0, lambda: self.status_label.config(text="✅ پردازش کامل شد"))
            self.details_label.after(0, lambda: self.details_label.config(text=result_text))

        except Exception as e:
            self.status_label.after(0, lambda: self.status_label.config(text="❌ پردازش ناموفق بود"))
            self.details_label.after(0, lambda: self.details_label.config(text="مجدد عکس بگیرید"))

    def show_manual_mode(self):
        self.clear_frames()

        # مخفی کردن فریم عکس
        if self.image_frame.winfo_ismapped():
            self.image_frame.pack_forget()
        self.img_label.config(image=None)
        self.img_label.image = None

        self.manual_data.clear()
        self.manual_index = 1

        # وقتی در مد manual هستیم، ابتدا صفحه سوالات میاد
        self.show_manual_question()

        self.toggle_btn.config(text="نمره‌شمار")

    def show_manual_question(self):
        for widget in self.right_frame.winfo_children():
            widget.destroy()

        question_label = tk.Label(self.right_frame, text=f"سؤال {self.manual_index}", font=(FONT, 18))
        question_label.pack(pady=(20, 10))

        form_frame = tk.Frame(self.right_frame)
        form_frame.pack(pady=10)

        tk.Label(form_frame, text="جواب:", font=(FONT, 14)).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.answer_entry = tk.Entry(form_frame, font=(FONT, 14))
        self.answer_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="دقت:", font=(FONT, 14)).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.accuracy_entry = tk.Entry(form_frame, font=(FONT, 14))
        self.accuracy_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="نمره:", font=(FONT, 14)).grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.score_entry = tk.Entry(form_frame, font=(FONT, 14))
        self.score_entry.grid(row=2, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(self.right_frame)
        btn_frame.pack(pady=10)

        next_btn = tk.Button(btn_frame, text="سؤال بعدی", font=(FONT, 14), command=self.next_manual_question, takefocus=True)
        next_btn.pack(side="left", padx=10)

        finish_btn = tk.Button(btn_frame, text="اتمام سوالات", font=(FONT, 14), command=self.finish_manual, takefocus=True)
        finish_btn.pack(side="left", padx=10)

    def save_manual_entry(self):
        if hasattr(self, "answer_entry") and hasattr(self, "accuracy_entry") and hasattr(self, "score_entry"):
            try:
                answer = float(self.answer_entry.get().strip())
                accuracy = float(self.accuracy_entry.get().strip())
                score = float(self.score_entry.get().strip())
                if answer is not None or accuracy is not None or score is not None:
                    self.manual_data.append([answer, accuracy, score])
                return True
            except Exception as e:
                pass

    def next_manual_question(self):
        if self.save_manual_entry():
            self.manual_index += 1
        self.show_manual_question()

    def finish_manual(self):
        self.save_manual_entry()
        print("Settings: ", self.manual_data) # ( awnser, accuracy, score )

        # نرفتن به مد score، فقط صفحه آپلود عکس نمایش داده شود
        self.show_manual_upload_image()

    def show_manual_upload_image(self):
        self.clear_frames()
        if not self.image_frame.winfo_ismapped():
            self.image_frame.pack(expand=True)
        self.img_label.config(image=None)
        self.img_label.image = None

        if hasattr(self, "result_label") and self.result_label.winfo_exists():
            self.result_label.destroy()
        self.result_label = tk.Label(
            self.right_frame,
            text="لطفا عکس پاسخنامه را آپلود کنید",
            wraplength=400,
            justify="right",
            font=(FONT, 18),
            anchor="e"
        )
        self.result_label.pack(pady=20)

        if hasattr(self, "middle_frame") and self.middle_frame.winfo_exists():
            self.middle_frame.destroy()
        self.middle_frame = tk.Frame(self.right_frame)
        self.middle_frame.pack()

        if hasattr(self, "status_label") and self.status_label.winfo_exists():
            self.status_label.destroy()
        self.status_label = tk.Label(
            self.middle_frame,
            text="",
            wraplength=400,
            justify="right",
            font=(FONT, 16),
            anchor="e",
            fg="blue"
        )
        self.status_label.pack(pady=10, anchor="e")

        if hasattr(self, "details_label") and self.details_label.winfo_exists():
            self.details_label.destroy()
        self.details_label = tk.Label(
            self.middle_frame,
            text="",
            wraplength=400,
            justify="right",
            font=(FONT, 14),
            anchor="e"
        )
        self.details_label.pack(pady=10, anchor="e")

        if hasattr(self, "upload_btn") and self.upload_btn.winfo_exists():
            if not self.upload_btn.winfo_ismapped():
                self.upload_btn.pack(pady=10)
            self.upload_btn.config(command=self.upload_image_manual_mode)
        else:
            self.upload_btn = tk.Button(self.left_frame, text="آپلود عکس", font=(FONT, 14), command=self.upload_image_manual_mode)
            self.upload_btn.pack(pady=10)

        # دکمه سوییچ متن باید متناسب با مود manual باشه
        self.toggle_btn.config(text="نمره‌شمار")

    def upload_image_manual_mode(self):
        file_path = filedialog.askopenfilename(filetypes=[("تصاویر", "*.jpg *.jpeg *.png")])
        if not file_path:
            return

        # پاک کردن متن راهنما وقتی عکس آپلود شد
        if hasattr(self, "result_label") and self.result_label.winfo_exists():
            self.result_label.destroy()

        image = Image.open(file_path)
        image = ImageOps.exif_transpose(image)

        max_width, max_height = 400, 800
        image.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

        tk_img = ImageTk.PhotoImage(image)
        self.img_label.config(image=None)
        self.img_label.image = None
        self.img_label.config(image=tk_img)
        self.img_label.image = tk_img

        threading.Thread(target=self.process_image_manual_mode, args=(file_path,), daemon=True).start()

    def process_image_manual_mode(self, file_path):
        self.status_label.config(text="⏳ در حال پردازش...")
        self.details_label.config(text="")

        try:
            result, total_score = correction(file_path, self.manual_data)

            # اگر خروجی خطا بود
            if isinstance(result, Exception):
                raise result

            # اگر لیست از نتایج بود
            if isinstance(result, list):
                result_text = f"📋 نتایج تصحیح\t نمره: {total_score}\n"
                for idx, item in enumerate(result, 1):
                    user_answer = item.get("answer", "?")
                    score = item.get("score", "?")
                    result_text += f"سؤال {idx}\n  پاسخ برگه: {user_answer}\n  نمره: {score}\n\n"
            else:
                result_text = f"نتیجه: {result}"

            self.status_label.after(0, lambda: self.status_label.config(text="✅ پردازش کامل شد"))
            self.details_label.after(0, lambda: self.details_label.config(text=result_text))

        except Exception as e:
            self.status_label.after(0, lambda: self.status_label.config(text="❌ پردازش ناموفق بود"))
            self.details_label.after(0, lambda: self.details_label.config(text="لطفاً دوباره تلاش کنید"))
            print("❌ Error in correction:", e)

def safe_exit():
    try:
        app.app_running = False
        root.destroy()
    except:
        pass

root = tk.Tk()
app = TasheehYarApp(root)
root.protocol("WM_DELETE_WINDOW", safe_exit)
root.mainloop()