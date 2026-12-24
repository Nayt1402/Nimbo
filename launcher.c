#include <windows.h>
#include <wchar.h>
#include <string.h>
typedef int (__cdecl *PythonMain)(int,wchar_t **);
int WINAPI WinMain(HINSTANCE a,HINSTANCE b,LPSTR args,int show){
    wchar_t exe[4096],base[4096],dll[4200],script[4200];
    DWORD n=GetModuleFileNameW(NULL,exe,4096);
    if(!n || n>=4096) return 1;
    wcscpy(base,exe);
    *wcsrchr(base,L'\\')=0;
    swprintf(dll,4200,L"%ls\\runtime\\python313.dll",base);
    swprintf(script,4200,L"%ls\\runtime\\main.py",base);
    SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_DEFAULT_DIRS);
    HMODULE py=LoadLibraryExW(dll,NULL,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_DEFAULT_DIRS);
    PythonMain run=py?(PythonMain)GetProcAddress(py,"Py_Main"):NULL;
    if(!run || GetFileAttributesW(script)==INVALID_FILE_ATTRIBUTES){
        MessageBoxW(NULL,L"Extract the complete Nimbo ZIP first.",L"Nimbo",MB_ICONERROR);
        return 1;
    }
    wchar_t *argv[]={exe,script,L"--background",NULL};
    return run(strstr(args,"--background")?3:2,argv);
}
