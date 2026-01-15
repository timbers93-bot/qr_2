import tkinter as tk
from tkinter import messagebox, filedialog
import qrcode
from PIL import Image, ImageTk
import os

class DraggableQRCodeWindow:
    """드래그 가능한 QR 코드 생성기 윈도우"""
    
    def __init__(self, parent_manager, window_id):
        self.parent_manager = parent_manager
        self.window_id = window_id
        
        # 독립적인 Toplevel 윈도우 생성
        self.window = tk.Toplevel()
        self.window.title(f"QR 코드 생성기 #{window_id}")
        self.window.geometry("520x580")
        self.window.resizable(False, False)
        self.window.configure(bg="#f0f0f0")
        
        # XP 스타일 설정
        self.setup_xp_style()
        
        # 드래그 가능 설정
        self.drag_data = {"x": 0, "y": 0}
        self.setup_drag()
        
        # QR 코드 이미지 저장
        self.qr_image = None
        self.qr_pil_image = None
        
        # 닫기 이벤트
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # UI 구성
        self.create_ui()
    
    def setup_xp_style(self):
        """Windows XP 스타일 설정"""
        self.window.configure(bg="#ecf0f1")
        
    def setup_drag(self):
        """윈도우를 드래그 가능하게 설정"""
        self.window.bind("<Button-1>", self.on_button_press)
        self.window.bind("<B1-Motion>", self.on_button_drag)
    
    def on_button_press(self, event):
        """마우스 버튼 클릭 이벤트"""
        self.drag_data["x"] = event.x_root - self.window.winfo_x()
        self.drag_data["y"] = event.y_root - self.window.winfo_y()
    
    def on_button_drag(self, event):
        """윈도우 드래그 이벤트"""
        x = event.x_root - self.drag_data["x"]
        y = event.y_root - self.drag_data["y"]
        self.window.geometry(f"+{x}+{y}")
    
    def create_ui(self):
        """UI 생성"""
        # 제목
        title_frame = tk.Frame(self.window, bg="#0060c0", height=30)
        title_frame.pack(fill="x", padx=1, pady=1)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text=f"QR 코드 생성기 #{self.window_id}", 
                               font=("MS Sans Serif", 10, "bold"), bg="#0060c0", fg="white")
        title_label.pack(side="left", padx=5, pady=3)
        
        # 메인 컨테이너
        main_frame = tk.Frame(self.window, bg="#ecf0f1")
        main_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 입력 영역
        input_label = tk.Label(main_frame, text="URL 또는 텍스트:", 
                              font=("MS Sans Serif", 9), bg="#ecf0f1")
        input_label.pack(anchor="w", pady=(5, 2))
        
        self.url_entry = tk.Entry(main_frame, font=("MS Sans Serif", 9), relief="sunken", bd=2)
        self.url_entry.pack(fill="x", pady=(0, 8))
        self.url_entry.bind("<Return>", lambda e: self.generate_qr())
        
        # 버튼 영역
        button_frame = tk.Frame(main_frame, bg="#ecf0f1")
        button_frame.pack(fill="x", pady=(0, 8))
        
        self.generate_btn = self.create_xp_button(button_frame, "생성", self.generate_qr)
        self.generate_btn.pack(side="left", padx=(0, 3))
        
        self.save_btn = self.create_xp_button(button_frame, "저장", self.save_qr)
        self.save_btn.pack(side="left", padx=(0, 3))
        self.save_btn.config(state="disabled")
        
        clear_btn = self.create_xp_button(button_frame, "초기화", self.clear)
        clear_btn.pack(side="left")
        
        # QR 코드 이미지 프레임
        image_label = tk.Label(main_frame, text="QR 코드 미리보기", 
                              font=("MS Sans Serif", 9), bg="#ecf0f1")
        image_label.pack(anchor="w", pady=(5, 2))
        
        # 캔버스
        self.canvas = tk.Canvas(main_frame, bg="white", width=280, height=280, 
                               relief="sunken", bd=2, highlightthickness=1)
        self.canvas.pack(pady=5)
        
        # 상태 메시지
        self.status_label = tk.Label(main_frame, text="준비 완료", 
                                     font=("MS Sans Serif", 8), bg="#ecf0f1", fg="#000080")
        self.status_label.pack(anchor="w", pady=(2, 0))
    
    def create_xp_button(self, parent, text, command):
        """XP 스타일 버튼 생성"""
        btn = tk.Button(parent, text=text, command=command, 
                       font=("MS Sans Serif", 9), width=8, height=1,
                       relief="raised", bd=2, bg="#ece9d8", activebackground="#dfdbcd")
        return btn
    
    def generate_qr(self):
        """QR 코드 생성"""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning("경고", "URL 또는 텍스트를 입력해주세요!")
            return
        
        try:
            # QR 코드 생성
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,
                border=2,
            )
            qr.add_data(url)
            qr.make(fit=True)
            
            # PIL 이미지로 변환
            self.qr_pil_image = qr.make_image(fill_color="black", back_color="white")
            
            # 캔버스에 표시하기 위해 크기 조정
            display_image = self.qr_pil_image.resize((280, 280), Image.Resampling.LANCZOS)
            self.qr_image = ImageTk.PhotoImage(display_image)
            
            # 캔버스에 이미지 표시
            self.canvas.create_image(140, 140, image=self.qr_image)
            
            # 상태 업데이트
            display_url = url[:30] + "..." if len(url) > 30 else url
            self.status_label.config(text=f"✓ 생성 완료: {display_url}", fg="#008000")
            self.save_btn.config(state="normal")
            
        except Exception as e:
            messagebox.showerror("오류", f"QR 코드 생성에 실패했습니다:\n{str(e)}")
            self.status_label.config(text="오류 발생", fg="#c00000")
    
    def save_qr(self):
        """QR 코드 이미지 저장"""
        if self.qr_pil_image is None:
            messagebox.showwarning("경고", "먼저 QR 코드를 생성해주세요!")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG 이미지", "*.png"), ("JPEG 이미지", "*.jpg"), 
                      ("BMP 이미지", "*.bmp"), ("모든 파일", "*.*")]
        )
        
        if file_path:
            try:
                self.qr_pil_image.save(file_path)
                messagebox.showinfo("성공", f"QR 코드가 저장되었습니다:\n{file_path}")
                self.status_label.config(text=f"✓ 저장 완료", fg="#008000")
            except Exception as e:
                messagebox.showerror("오류", f"파일 저장에 실패했습니다:\n{str(e)}")
    
    def clear(self):
        """입력 필드 및 이미지 초기화"""
        self.url_entry.delete(0, tk.END)
        self.canvas.delete("all")
        self.qr_image = None
        self.qr_pil_image = None
        self.status_label.config(text="준비 완료", fg="#000080")
        self.save_btn.config(state="disabled")
    
    def on_close(self):
        """윈도우 종료"""
        self.parent_manager.remove_window(self.window_id)
        self.window.destroy()


class QRCodeManager:
    """QR 코드 생성기 창 관리"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("QR 코드 생성기 - 다중 창 관리")
        self.root.geometry("400x200")
        self.root.resizable(False, False)
        self.root.configure(bg="#ecf0f1")
        
        # XP 스타일 설정
        self.setup_xp_style()
        
        # 창 관리
        self.windows = {}
        self.window_count = 0
        self.max_windows = 5
        
        # UI 구성
        self.create_ui()
    
    def setup_xp_style(self):
        """Windows XP 스타일 설정"""
        pass
    
    def create_ui(self):
        """UI 생성"""
        # 제목 프레임
        title_frame = tk.Frame(self.root, bg="#0060c0", height=40)
        title_frame.pack(fill="x", padx=1, pady=1)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(title_frame, text="QR 코드 생성기 관리", 
                              font=("MS Sans Serif", 14, "bold"), bg="#0060c0", fg="white")
        title_label.pack(side="left", padx=10, pady=5)
        
        # 메인 프레임
        main_frame = tk.Frame(self.root, bg="#ecf0f1")
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 설명 라벨
        desc_label = tk.Label(main_frame, 
                             text="새로운 QR 코드 생성기 창을 열 수 있습니다.\n(최대 5개까지 동시 사용 가능)\n\n각 창은 마우스로 드래그하여 움직일 수 있습니다.",
                             font=("MS Sans Serif", 9), bg="#ecf0f1", justify="left")
        desc_label.pack(anchor="w", pady=(0, 15))
        
        # 버튼 프레임
        button_frame = tk.Frame(main_frame, bg="#ecf0f1")
        button_frame.pack(fill="x", pady=10)
        
        # 새로운 창 띄우기 버튼
        self.new_window_btn = tk.Button(button_frame, text="새로운 창 띄우기", 
                                        command=self.create_new_window,
                                        font=("MS Sans Serif", 10, "bold"), width=20, height=2,
                                        relief="raised", bd=2, bg="#ece9d8", activebackground="#dfdbcd")
        self.new_window_btn.pack(pady=5)
        
        # 상태 정보 프레임
        status_frame = tk.Frame(main_frame, bg="#ecf0f1")
        status_frame.pack(fill="x", pady=(20, 0))
        
        # 현재 열린 창 개수 표시
        self.status_label = tk.Label(status_frame, text="현재 열린 창: 0개 / 5개", 
                                     font=("MS Sans Serif", 9), bg="#ecf0f1", fg="#000080")
        self.status_label.pack(anchor="w")
    
    def create_new_window(self):
        """새로운 QR 코드 생성기 창 생성"""
        if len(self.windows) >= self.max_windows:
            messagebox.showwarning("경고", f"최대 {self.max_windows}개의 창만 열 수 있습니다!")
            return
        
        self.window_count += 1
        window_id = self.window_count
        
        # 새로운 창 생성
        qr_window = DraggableQRCodeWindow(self, window_id)
        self.windows[window_id] = qr_window
        
        # 상태 업데이트
        self.update_status()
    
    def remove_window(self, window_id):
        """윈도우 제거"""
        if window_id in self.windows:
            del self.windows[window_id]
            self.update_status()
    
    def update_status(self):
        """상태 정보 업데이트"""
        count = len(self.windows)
        self.status_label.config(text=f"현재 열린 창: {count}개 / {self.max_windows}개")
        
        # 5개가 모두 열리면 버튼 비활성화
        if count >= self.max_windows:
            self.new_window_btn.config(state="disabled")
        else:
            self.new_window_btn.config(state="normal")


def main():
    root = tk.Tk()
    manager = QRCodeManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
