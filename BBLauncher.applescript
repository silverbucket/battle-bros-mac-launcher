on runningProcess(pattern)
    -- macOS can truncate ucomm to 16 characters for Wine processes.
    try
        do shell script "/bin/ps -axo ucomm= | /usr/bin/grep -Eiq " & quoted form of pattern
        return true
    on error
        return false
    end try
end runningProcess

on run
    if runningProcess("^BattleBrothers[.]e(xe)?[[:space:]]*$") then
        display alert "Battle Brothers is already running." message "If you see an OpenGL error, close it and open BBLauncher again."
        return
    end if
    if not runningProcess("^steam[.]exe[[:space:]]*$") then
        display alert "Open Steam in CrossOver first." message "Once Steam is ready, open BBLauncher again."
        return
    end if
    try
        do shell script "/usr/bin/xcode-select -p"
    on error
        display alert "Apple’s Command Line Tools are needed for setup." message "Finish installing them, then open BBLauncher again."
        do shell script "/usr/bin/xcode-select --install"
        return
    end try
    set launcher to POSIX path of (path to resource "launch.sh")
    set logFile to (POSIX path of (path to library folder from user domain)) & "Logs/BBLauncher.log"
    do shell script "umask 077; /usr/bin/nohup /bin/bash " & quoted form of launcher & " </dev/null >" & quoted form of logFile & " 2>&1 &"
end run
