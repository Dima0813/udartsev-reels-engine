# Offline dependencies (Windows x64, Python 3.12)

If PyPI downloads fail, you can obtain the pinned packages on another computer with internet access and copy the wheels. Python 3.12 must already be installed on the Windows target. No paid services are required.

From a terminal on the internet-connected computer, download the Windows x64 wheels directly using pip:
 
```text
python -m pip download --only-binary=:all: --platform win_amd64 --python-version 3.12 --implementation cp --abi cp312 --dest wheels Pillow==11.3.0 imageio-ffmpeg==0.6.0
```

Copy the entire wheels folder into the extracted Windows project, next to CHECK_WINDOWS.cmd. Run CHECK_WINDOWS.cmd to verify, or START_EDITOR.cmd to open the editor. All Windows launchers use **only local packages** if the wheels folder exists. Remove the folder if you want to restore the normal online setup.

Русский: при SSL-ошибках скачайте пакеты указанной командой на компьютере с доступом к PyPI, перенесите папку wheels в папку проекта и дважды нажмите START_EDITOR.cmd для редактора или CHECK_WINDOWS.cmd для проверки. Не отключайте проверку сертификатов. Если проверка не прошла, приложите обезличенный CHECK.txt к отчёту об ошибке.

Packages are from [Pillow](https://pypi.org/project/pillow/11.3.0/) and [imageio-ffmpeg](https://pypi.org/project/imageio-ffmpeg/0.6.0/). The wheels and their binaries are not included in this repository.
