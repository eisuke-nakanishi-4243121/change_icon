from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.clock import Clock
import sqlite3
import glob
import os


class ImageDatabase:
    def __init__(self, db_name='images.db'):
        self.db_name = db_name
        self.init_db()

    def init_db(self):
        """データベースとテーブルを初期化"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                description TEXT,
                display_order INTEGER
            )
        ''')
        conn.commit()
        conn.close()

    def register_images(self, image_dir='assets/img'):
        """指定ディレクトリの画像をDBに登録"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        # 既存のデータをクリア
        cursor.execute('DELETE FROM images')

        # 画像ファイルを検索して登録
        image_files = glob.glob(f'{image_dir}/*.jpg') + glob.glob(f'{image_dir}/*.png')
        image_files.sort()

        for order, filepath in enumerate(image_files, start=1):
            filename = os.path.basename(filepath)
            cursor.execute('''
                INSERT INTO images (filename, filepath, description, display_order)
                VALUES (?, ?, ?, ?)
            ''', (filename, filepath, f'猫の写真 {order}', order))

        conn.commit()
        conn.close()

    def get_all_images(self):
        """DBから全画像情報を取得（表示順でソート）"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT filename, filepath, description FROM images ORDER BY display_order')
        results = cursor.fetchall()
        conn.close()
        return results


class ChangeIconApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = ImageDatabase()
        self.image_data = []
        self.current_index = 0

    def build(self):
        # 画像をDBに登録
        self.db.register_images('assets/img')

        # DBから画像リストを取得
        self.image_data = self.db.get_all_images()

        if not self.image_data:
            return Label(text="画像が見つかりません", font_size='24sp')

        # 縦方向のレイアウト
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # 日本語テキストラベル
        filename, filepath, description = self.image_data[0]
        self.label = Label(text=f"猫のスライドショー\n{description}\n({filename})",
                          font_name='/system/fonts/NotoSansCJK-Regular.ttc',
                          font_size='20sp',
                          halign='center',
                          size_hint=(1, 0.2))

        # 画像表示
        self.image_widget = Image(source=filepath,
                                  allow_stretch=True,
                                  keep_ratio=True,
                                  size_hint=(1, 0.8))

        layout.add_widget(self.label)
        layout.add_widget(self.image_widget)

        # 3秒ごとに画像を切り替え
        Clock.schedule_interval(self.change_image, 3.0)

        return layout

    def change_image(self, dt):
        # 次の画像に切り替え
        self.current_index = (self.current_index + 1) % len(self.image_data)
        filename, filepath, description = self.image_data[self.current_index]
        self.image_widget.source = filepath
        self.label.text = f"猫のスライドショー\n{description}\n({filename})"


if __name__ == '__main__':
    ChangeIconApp().run()
