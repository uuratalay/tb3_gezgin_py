# tb3_gezgin_py

TurtleBot3'ü, SLAM ile çıkarılmış bir haritada **5 ayrı noktaya sırayla** götüren
ROS 2 (Humble) paketi. Noktalar koda gömülü değildir; `config/noktalar.yaml`
parametre dosyasından okunur. Her noktaya varış sonucu ekrana yazdırılır (bonus).

> Ön koşul: ROS 2 Humble + Nav2 + TurtleBot3 paketleri kurulu olmalı.
> Her yeni terminalde robot modelini seç:
> ```bash
> export TURTLEBOT3_MODEL=burger
> source /opt/ros/humble/setup.bash
> ```

---

## 0) Paketi derle

```bash
cd ~/turtlebot3_ws
colcon build --packages-select tb3_gezgin_py
source install/setup.bash
```

---

## 1) Harita çıkar (SLAM) ve kaydet

Üç ayrı terminal (her birinde `export TURTLEBOT3_MODEL=burger`):

```bash
# Terminal 1 — simülasyon dünyası
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py

# Terminal 2 — SLAM
ros2 launch turtlebot3_cartographer cartographer.launch.py use_sim_time:=True

# Terminal 3 — klavyeyle robotu gezdir (haritayı doldur)
ros2 run turtlebot3_teleop teleop_keyboard
```

Dünyanın tamamını gezip harita netleşince **4. terminalde** kaydet:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/map
```

Bu `~/map.pgm` ve `~/map.yaml` dosyalarını üretir. İkisini pakete kopyala:

```bash
cp ~/map.pgm ~/map.yaml ~/turtlebot3_ws/src/tb3_gezgin_py/maps/
```

---

## 2) Tüm terminalleri kapat, haritadan devam et

SLAM'i kapat. Artık kayıtlı haritayla **lokalizasyon + navigasyon** çalıştıracağız.

```bash
# Terminal 1 — simülasyon dünyası
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py

# Terminal 2 — Nav2 (kayıtlı haritayla)
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
    use_sim_time:=True \
    map:=$HOME/map.yaml
```

RViz2 açılır. Robot başlangıçta (0,0) noktasında doğar; gezgin düğümü başlangıç
konumunu otomatik gönderir (`baslangic` parametresi). İsteğe bağlı olarak RViz'de
**2D Pose Estimate** ile de elle verebilirsin.

---

## 3) Gezgin düğümünü çalıştır (5 noktaya git)

```bash
# Terminal 3
source ~/turtlebot3_ws/install/setup.bash
ros2 launch tb3_gezgin_py gezgin.launch.py
```

veya launch'suz, parametre dosyasını elle vererek:

```bash
ros2 run tb3_gezgin_py gezgin --ros-args \
    --params-file ~/turtlebot3_ws/src/tb3_gezgin_py/config/noktalar.yaml
```

Robot sırayla 5 noktaya gider; her noktada `SONUC: VARILDI` / `BASARISIZ`
satırını ekrana yazar, sonda `X/5 noktaya ulaşıldı` özetini basar.

---

## 4) RViz2 ekran görüntüsü

Robot noktalar arasında gezerken RViz2 penceresinin ekran görüntüsünü al
(`PrtSc` veya `gnome-screenshot`). Haritayı, robotu ve planlanan yolu göster.

---

## Noktaları değiştirmek

`config/noktalar.yaml` içindeki `x`, `y` (metre) ve `yaw` (radyan) listelerini
düzenle. Üç liste de **aynı uzunlukta** olmalı. Kodu tekrar derlemene gerek yok;
`--params-file` ile yeni dosyayı vermen yeterli.

---

## Sık karşılaşılan sorunlar

- **Robot kıpırdamıyor / "Nav2 aktif bekleniyor" takılıyor:** Nav2 tam ayağa
  kalkmamıştır. 2. adımdaki navigation2 launch'ın hatasız açıldığından ve RViz'de
  haritanın göründüğünden emin ol.
- **Hedefe ulaşamıyor (BASARISIZ):** O nokta engele/duvara denk geliyor olabilir.
  `noktalar.yaml`'daki değeri boş bir alana çek.
- **Konum şaşmış:** RViz'de **2D Pose Estimate** ile robotun gerçek konumunu
  yeniden işaretle.
- **`use_sim_time` uyarıları:** Simülasyonda tüm düğümler `use_sim_time:=True`
  ile açılmalı (yukarıdaki komutlarda var).

---

## GitHub'a yükleme ve teslim

```bash
# Bir kez: kimliğini tanıt
git config --global user.name "Ad Soyad"
git config --global user.email "ad@ornek.com"

cd ~/turtlebot3_ws/src/tb3_gezgin_py
echo "__pycache__/" > .gitignore
git init
git add .
git commit -m "Odev: TurtleBot3 bes nokta gezinme"
git branch -M main
git remote add origin https://github.com/KULLANICI_ADI/tb3_gezgin_py.git
git push -u origin main
```

Şifre yerine **Personal Access Token** gir. Depo **Public** olsun; `maps/`
klasöründeki `map.pgm` ve `map.yaml` ile RViz ekran görüntüsünün yüklendiğini
doğrula. Depo bağlantısını teslim kanalından gönder.
