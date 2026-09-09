# Build Instructions for Todo & Notes App

## Prerequisites

Make sure you have the following installed:

- **C++ Compiler** with C++17 support (GCC 8+, Clang 7+, or MSVC 2019+)
- **CMake** 3.10 or higher

### Installing Dependencies

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
```

#### Fedora/RHEL
```bash
sudo dnf install gcc-c++ cmake
```

#### macOS
```bash
xcode-select --install
brew install cmake
```

#### Windows
Install Visual Studio 2019 or later with C++ development tools, or use WSL.

## Building

### Linux/macOS

```bash
cd todo_notes_app
mkdir build
cd build
cmake ..
cmake --build .
```

### Windows (Command Line)

```bash
cd todo_notes_app
mkdir build
cd build
cmake .. -G "Visual Studio 16 2019"
cmake --build . --config Release
```

### Windows (PowerShell)

```powershell
cd todo_notes_app
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

## Running

After building, run the executable:

### Linux/macOS
```bash
./todo_notes_app
```

### Windows
```bash
.\Release\todo_notes_app.exe
```

Or simply use the provided script:
```bash
./run.sh
```

## Quick Start

For the quickest setup on Linux/macOS:

```bash
git clone <repository-url>
cd todo_notes_app
chmod +x run.sh
./run.sh
```

## Troubleshooting

### Compiler doesn't support C++17
Make sure you have a recent compiler version:
- GCC 8 or later
- Clang 7 or later
- MSVC 2019 or later

### CMake not found
Install CMake using your package manager or download from https://cmake.org/download/

### Terminal doesn't display colors properly
Make sure your terminal supports ANSI escape codes. Most modern terminals do:
- Linux: GNOME Terminal, Konsole, Terminator
- macOS: Terminal.app, iTerm2
- Windows: Windows Terminal, ConEmu, or CMD on Windows 10+

### Unicode characters don't display
Ensure your terminal font supports Unicode box-drawing characters and emojis.
Recommended fonts:
- Fira Code
- JetBrains Mono
- Source Code Pro
- Cascadia Code

## Uninstalling

Simply delete the build directory and executable:

```bash
rm -rf build
rm todo_notes_app  # or todo_notes_app.exe on Windows
```
