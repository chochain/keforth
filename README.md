# keForth - eForth in Kotlin (and now Java)

**Turning Retired Android Phones into Live-Scriptable Embedded Nodes, Displays, and Edge Compute Engines**

Every year, hundreds of millions of perfectly functional Android smartphones are retired into drawers or discarded as e-waste simply because their OS updates have stopped or their batteries have degraded. Yet inside even a decade-old phone sits a multi-core ARM64 processor, gigabytes of RAM, a high-DPI touchscreen, Wi-Fi/Bluetooth radios, cameras, and a suite of MEMS sensors—far more hardware than most purpose-built microcontrollers or smart-home hubs.

**keForth** gives these devices a second life. By embedding a lightweight, zero-compile C++ **eForth** virtual machine directly inside an Android app (`com.gnii.keforth`), keForth transforms spare Android hardware into an interactive, programmable workstation, sensor hub, and graphics terminal—with no cloud dependencies, no heavy SDK builds, and instant live iteration.

<img alt="logo" src="https://github.com/chochain/keforth/blob/main/docs/img/keforth_logo_01.png" width="1000"/>
| | |
|---|---|
|<img alt="mandel2" src="https://github.com/chochain/keforth/blob/main/docs/img/keforth_mandel_snip02.png" width="512"/>|<img alt="mandel4" src="https://github.com/chochain/keforth/blob/main/docs/img/keforth_mandel_snip04.png" width="512"/>|

---

## Why Repurpose Old Phones with keForth?

* **Zero New Hardware Required:** Reuse phones you already own (even devices with swollen or removed batteries wired to an external 5V supply) instead of buying new development boards, displays, and sensor modules.
* **Native C++ Performance on Older Silicon:** Built around a compact, register-cached token-threaded C++ Forth engine (`ceforth`), keForth runs unboxed integer and fixed-point arithmetic directly on ARM64 registers. Even on a 2016 mid-range phone (Snapdragon 625 / Cortex-A53), keForth renders a `512 × 512` (256-iteration) Mandelbrot set faster than desktop CPython on an Intel Core i5/i7 iMac.
* **Interactive REPL & Scriptable Hardware:** Test words, read hardware sensors, control UI elements, and blit graphics live from the on-device console or over `adb`—eliminating the slow edit-compile-flash cycle.
* **Tiny Memory Footprint:** Separates uniform dictionary headers from a compact parameter memory block (`pmem`), keeping memory predictable and cache-friendly while leaving plenty of headroom for framebuffers and lookup tables.

---

## Architecture Overview

keForth bridges a portable C++ Forth core with Android's UI, graphics, and sensor subsystems through a minimal JNI layer:

```text
+---------------------------------------------------------------+
|                        Android UI Layer                       |
|  MainActivity  <--->  Esystem (Files/Sensors)  <--->  Logo2   |
|                              ^                          ^     |
+------------------------------|--------------------------|-----+
                               | JNI Bridge               |
                        (ceforth_jni.cpp)                 |
                               |                     js_blit()  
+------------------------------v--------------------------|-----+
|                     ceforth Native C++ VM                     |
|  Outer Interpreter  |  Token-Threaded Inner Loop  |   pmem    |
+---------------------------------------------------------------+
```

### Key Components

* **`ceforth.cpp` / `ceforth_sys.cpp`**: Portable C++ eForth engine featuring a 32-bit/16-bit token-threaded inner interpreter, cooperative multitasking, `DO...LOOP` / `+LOOP` / `FOR...NEXT` control structures, decompiler (`see`), and memory inspection (`dump`, `words`, `dict`).
* **`ceforth_jni.cpp`**: Lightweight JNI bridge connecting the background `Eforth` VM thread to `MainActivity` and `Elogo`.
* **`Elogo` / `Logo2` / `AndroidBlip`**: Dual-layer graphics canvas supporting both crisp native-resolution turtle vector graphics (`fd`, `rt`, `pc`, `tt`) and hardware-scaled scanline pixel blitting (`blit`) directly from Forth `pmem`.
* **`Esystem`**: Manages local Forth script storage (`include`, `included`, `.dir`), device sensor polling (`sense`, `sensor`), and Java API dispatch (`java`).

---

## Hardware & Graphics Primitives

keForth extends standard eForth with words tailored for interactive Android hardware control and graphics:

| Word | Stack Effect | Description |
| :--- | :--- | :--- |
| `blit` | `( y addr len -- )` | Blits a scanline of 32-bit `ARGB_8888` pixels directly from `pmem` to row `y` of the `Logo2` display buffer. |
| `java` | `( p1 ... pn addr u -- )` | Formats and dispatches commands to Android (`logo`, `sensors`, `font`, `load`). |
| `sense` | `( type period -- )` | Registers an Android hardware sensor (accelerometer, gyroscope, light, etc.) at the requested sampling period (`0` to disable). |
| `sensor` | `( addr n -- )` | Reads `n` live sensor values into `pmem` at `addr`. |
| `include` | `( "filename" -- )` | Loads and executes a `.fs` Forth script from the device's Forth directory. |
| `.dir` | `( -- )` | Lists available `.fs` scripts in the local Forth workspace. |
| `clock` | `( -- ms )` | Returns elapsed milliseconds for benchmarking and timing loops. |

---

## Example: Fixed-Point Mandelbrot & Scanline Blitting

keForth's `blit` word maps a compact `pmem` row buffer onto a hardware-accelerated Android `Bitmap`, allowing a `512 × 512` pixel buffer to scale cleanly to fill high-DPI phone screens with minimal memory overhead:

```forth
512      constant W
512      constant H
256      constant ITER
$1000000 constant F2I                  \ 8.24 fixed-point (1.0 = $1000000)

create row W cells allot

: mandel ( -- )
  W H s" logo raw %d %d" java          \ allocate 512x512 ARGB buffer on Android
  clock
  H 0 do
    i dY H */ minY - to cy
    one_row                            \ compute 512 pixels into row[]
    i row W blit                       \ push scanline via JNI to Logo2
  loop
  clock swap - . ." ms" cr ;
```

---

## Getting Started

1. **Install & Launch:** Build the Android project in Android Studio (or install the APK via `adb install`) on any spare Android device.
2. **Push Forth Scripts:** Transfer `.fs` scripts into the app's working directory:
   ```bash
   adb push mandel.fs /sdcard/Download/
   ```
3. **Run Interactively:** Open the keForth console on the phone (or mirror it to your desktop via `scrcpy`), type `.dir` to verify your files, and run:
   ```forth
   include mandel.fs
   mandel
   ```
   Tap the floating action button to toggle the `Logo2` graphics overlay.

---

Note: Though I've never tried, it's said that one can get app signed by Google [in Studio](https://developer.android.com/studio/publish/app-signing) or [uber-signer](https://github.com/patrickfav/uber-apk-signer) for release.

With the mass market of Android, the rich features from all walks of life can be brought into keForth and interact with. For example, a Turtle Graphics here and many more to have fun with.

## Some History

My entire carrier life was spent on enterprise backend systems. I've seen a lot of Java codes. Too much maybe. When Ruby came along, I was hoping that I never have to work on any Java again.

A few years ago, Dr. Ting found out that I knew Java and passed me his jeForth for help. We collaborated on it and finished his so called *Forth without Forth* in Java. He got excited, called it [ooeForth](https://github.com/chochain/ooeforth), and proudly presented to Silicon Valley Forth Interest Group in July 2021 meeting. After his passing 2022, I mothballed the project and never touched it again for 3+ years.

July 2025, I got a request (from Jeff Fox) fixing a bug. After that, I got a few free days and decided to spent some time refactor Dr. Ting's original single-file, ~400 lines packed, eForth source into modules. Maybe it's my age, this time, coding in Java was actually not bad at all or even pleasant at times.

I sort of appointed myself to carry the eForth lineage from Bill Muench and Dr. Ting. My [eforth](https://github.com/chochain/eforth) in 100% C++ is mature but, IMO, it will stay as a learning tool as was originally designed for. Facing the proliferation of Python, Rust, Go, ..., I don't see it is going anywhere. So, I took eForth to micro-controllers where it might still shines i.e. [eForth1](https://github.com/chochain/eForth1) and [nanoForth](https://github.com/chochain/nanoForth). These low-cost but tight MCUs, i.g. Arduino UNO/Nano, and ESP32, bought a lot of joy and fulfillment. However, they are mostly past-time.

I thought Java has faded quietly into the sunset. But, on one occasion, I saw a statistics on mobile phone market shares where Andriod still owns ~70% and suddenly dawned on me that Java is still alive and kicking in billions of devices. For $20, I can get one that has 64GB memory, 8-cores CPU at 2.0GHz, hi-res display, multiple cameras, WiFi, Bluetooth, GPS, G-seensor.... and the battery to run for a full day. My my my!

Then I bumped into Kotlin. So, here we are!

### Kotlin-based eForth on Linux et al.
Though overtaken by Java. Kotlin was how this project started. Just setup Waydroid, the container-based Android emulator, with Termnux. I'm sure there are other ways but, for a newbie Android app person, it gets me a comfortable place started with.

```Bash
    # install kotlinc (either via snap or apt install)
    
    $ git clone this_repo
    $ cd keforth
    
    $ kotlinc src/Eforth.kt src/eforth/*.kt -include-runtime -d tests/Eforth.jar
    $ java -jar tests/Eforth.jar
```
<img src="https://github.com/chochain/keforth/blob/main/docs/img/android_eforth_01.png" width="800" />

## TODO
1. Review - Android
<pre>
    + Sensors
        * Motion:      Accelerometer, Gravity, Linear Acceleration, Gyroscope, Rotation Vector (motion)
        * Position:    Orientation, Magnetic Field (direction)
        * Environment: Temperature, Pressure, Light, Proximity (close to ear), Humidity
        * Guesture:    << merge hand2eye project
    + Media
        * Video/Audio << merge webrtc project
        * Text-To-Speach
        * [MQTT Mosquitto example](https://highvoltages.co/iot-internet-of-things/mqtt-broker-on-android/), [Paho example](https://medium.com/@basitmukhtar210/connecting-to-an-mqtt-server-on-android-using-eclipse-paho-client-6f5ee42c7191)
        * [WebRTC GetStream.IO](https://getstream.io/resources/projects/webrtc/platforms/android-kotlin/)
    + Communication
        * Bluetooth - [EasyBle](https://github.com/Ficat/EasyBle)
        * Telephony
    + UI
        * Jetpack
          - Navigation
          - Paging
          - Slice
          - WorkManager
        * [Adafruit IO Dashboard](https://learn.adafruit.com/adafruit-io-basics-dashboards/creating-a-dashboard)
          - text box (value, multi-line)
          - screen divider (horizontal, vertical)
          - image (base64 encoded)
          - icon (static icon)
          - indicator (on/off color)
          - num pad (3x4 keypad)
          - remote control (NEC)
          - stream (text feeds)
          - button (on/off, reset)
          - gauge (temperature, humidity, value setting)
          - slider (value setting)
          - color picker
          - chart (temperature, slider value)
          - link (graph in dashboard)
          - battery gague
        * [ThingsBoard Dashboard](https://thingsboard.io/docs/user-guide/dashboards/) - prettier
        * [Blynk Web Console](https://www.blynk.io/platform/web-console) - better controls
    + Object
        * instantiate from string
        * invokedynamic (instead of reflection).
          [First Taste](https://blog.headius.com/2008/09/first-taste-of-invokedynamic.html),
          [Secret](https://www.infoq.com/articles/Invokedynamic-Javas-secret-weapon/)
          [Indy](https://stackoverflow.com/questions/6638735/whats-invokedynamic-and-how-do-i-use-it)
        * lookup by hashcode (kept in map)
</pre>

2. Review - Comparables
<pre>
   + JNI - [Example](https://medium.com/@sarafanshul/jni-101-introduction-to-java-native-interface-8a1256ca4d8e)
   + Robot
      * [OpenBot](https://github.com/ob-f/OpenBot/blob/master/android/robot/src/main/java/org/openbot/OpenBotApplication.java)
      * [Smartphone Robot](https://www.voltpaperscissors.com/diy-smartphone-robot)
      * [MIT App Inventor](https://github.com/mit-cml/appinventor-sources)
   + Cordova - Google's cross-platform WebView
   + FireBase - Cloud Messaging, Chat API (for remote access)
   + DroidScript - Javascript + Python
   + Roboto - JRuby + React
   + ButterKnife => ViewBinding, DataBinding vs Jetpack Compose
   + AndroidClock => Forth-base solution
</pre>

3. Android Project - Jetpack Compose + Material Design
<pre>
    + Backdrop => layered
       + Cards => keforth responses
       + Divider
    + Floating Action Button
       + Chips << cmd input
    + Side Sheets => words (sorted), ss_dump
    + Tooltip => see
</pre>

## References
    - [Su keforth](https://lastnames.myheritage.tw/last-name/su_keforth)
    - [Emulator without Android Studio](https://dev.to/shivams136/run-android-emulator-without-installing-android-studio-3ji)
    - [Waydroid](https://ubuntuhandbook.org/index.php/2023/12/waydroid-run-android-apps-ubuntu/)
    - Bliss OS ... 202506 pending next release
    - [kforth](https://github.com/dblsaiko/kforth), a more classic approach
    - [exercism - Community Solutions](https://exercism.org/tracks/kotlin/exercises/forth/solutions), over a hundred "new kids" tried this, though missing out big time without definding words

## License

Open-source for education, experimentation, and keeping capable hardware out of landfills.

