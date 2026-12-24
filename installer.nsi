Unicode True
!include "MUI2.nsh"
!include "x64.nsh"
Name "Nimbo 0.7.0"
OutFile "NimboSetup.exe"
InstallDir "$LOCALAPPDATA\Programs\Nimbo"
RequestExecutionLevel user
Icon "clip.ico"
SetCompressor /SOLID zlib
!define MUI_FINISHPAGE_RUN "$INSTDIR\Nimbo.exe"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Russian"
!insertmacro MUI_LANGUAGE "English"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Nimbo"
Function .onInit
${IfNot} ${RunningX64}
 Abort
${EndIf}
MessageBox MB_OKCANCEL "Nimbo 0.7.0 — Windows x64$\r$\nЗакройте старую версию через значок → Выход.$\r$\nУстановить в $INSTDIR? При первом запуске включается автозапуск." IDOK +2
Abort
FunctionEnd
Section
SetOutPath "$INSTDIR"
File /r "payload\*"
WriteUninstaller "$INSTDIR\Uninstall.exe"
CreateShortCut "$SMPROGRAMS\Nimbo.lnk" "$INSTDIR\Nimbo.exe"
WriteRegStr HKCU "${KEY}" "DisplayName" "Nimbo"
WriteRegStr HKCU "${KEY}" "DisplayVersion" "0.7.0"
WriteRegStr HKCU "${KEY}" "DisplayIcon" "$INSTDIR\Nimbo.exe"
WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Nimbo"
StrCmp $0 "" +2
WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Nimbo" '"$INSTDIR\Nimbo.exe" --background'
SectionEnd
Section "Uninstall"
ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Nimbo"
StrCmp $0 '"$INSTDIR\Nimbo.exe" --background' 0 +2
DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "Nimbo"
DeleteRegKey HKCU "${KEY}"
Delete "$SMPROGRAMS\Nimbo.lnk"
!include "remove.nsh"
Delete "$INSTDIR\Uninstall.exe"
RMDir "$INSTDIR"
SectionEnd
