## Rebuild from zero, ASUS
    > mkdir -p ~/Android/Sdk/cmdline-tools
    > sudo apt update && sudo apt install openjdk-17-jdk adb
#download cmdline-tools (not entire studio) from developer.android.com/studio
    to /u01/src/commandlinetools-linux-*-latest.zip
    > unzip it to ~/Android/Sdk/cmdline-tools/22.0 (or whichever version)
    > ln -s 22.0 latest
#add following to PATH
    ~/Android/Sdk/platform-tools <<= adb
    ~/Android/Sdk/cmdline-tools/latest/bin <<= sdkmanager
#add following to ENV
    setenv  JAVA_HOME          /usr/lib/jvm/java-17-openjdk-amd64
    setenv  ANDROID_HOME       $HOME/Android/Sdk
    setenv  ANDROID_SDK_ROOT   $ANDROID_HOME
#accept credentials    
    > yes | sdkmanager --licenses
#permission on Android devices
    > plug in to Android phone and enable Debugging
# rebuild
./gradlew tasks #to see tasks
./gradlew build #to install SDK Build-Tools 35,36,37 and build entire project

# quickies
>    ./gradlew assembleDebug  #build only debug APK, skip unit tests
>    ./gradlew installDebug   #build APK and install onto Android phone
>    ./gradlew test           #run only unit tests

## Manual install to Android device
adb kill-server && adb start-server  #to restart adb
adb devices                   #list attached devices
adb uninstall com.keforth.MainActivity
adb install app/build/outputs/apk/debug/app-arm64-v8a-debug.apk 
adb push tests/logo.fs /storage/emulated/0/Download/

## Manual install to Waydroid
adb install app/build/outputs/apk/debug/app-debug.apk
sudo cp tests/logo.fs ~/.local/share/waydroid/data/media/0/Download
