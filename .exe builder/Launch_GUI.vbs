Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
folder = fso.GetParentFolderName(WScript.ScriptFullName)
script = folder & "\FF8_CSR_FinalDisc_Patcher.pyw"
shell.Run "cmd /c py -3 """ & script & """", 0, False
