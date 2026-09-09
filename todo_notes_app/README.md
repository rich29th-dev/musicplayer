# 📝 Todo & Notes App

A beautiful, fully functional terminal-based Todo and Notes application written in C++.

## Features

- ✨ **Beautiful Terminal UI** - Modern, colorful interface with box drawing characters
- 📋 **Todo Management** - Create, edit, delete, and complete todos
- 📝 **Notes** - Create and manage notes with categories
- 🏷️ **Categories** - Organize your todos and notes by category
- ⚡ **Priority Levels** - Set priority (Low, Medium, High) for todos
- 📅 **Due Dates** - Track due dates for your todos
- 💾 **Persistent Storage** - All data is saved to disk automatically
- ⌨️ **Keyboard Shortcuts** - Efficient keyboard-driven navigation

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `N` | Create new item |
| `E` | Edit selected item |
| `D` | Delete selected item |
| `S` | Save changes |
| `TAB` | Switch between Todos/Notes tabs |
| `↑/↓` | Navigate list |
| `H` | Toggle help popup |
| `Q` | Quit application |

## Building

### Prerequisites

- C++17 compatible compiler (GCC 8+, Clang 7+, or MSVC 2019+)
- CMake 3.10 or higher

### Build Instructions

```bash
# Clone the repository
cd todo_notes_app

# Create build directory
mkdir build
cd build

# Configure with CMake
cmake ..

# Build
cmake --build .

# Run
./todo_notes_app
```

### Windows Specific

```bash
mkdir build
cd build
cmake .. -G "Visual Studio 16 2019"
cmake --build . --config Release
```

## Usage

When you start the application:

1. You'll see two tabs: **Todos** and **Notes**
2. Use `TAB` to switch between them
3. Press `N` to create a new item
4. Use arrow keys to navigate
5. Press `E` to edit the selected item
6. Press `D` to delete
7. Press `H` to view all keyboard shortcuts
8. Press `Q` to quit

## Project Structure

```
todo_notes_app/
├── include/
│   ├── todo_app.h          # Data models and manager
│   ├── ui_renderer.h       # Terminal UI rendering
│   └── app_controller.h    # Application logic
├── src/
│   ├── main.cpp            # Entry point
│   ├── todo_app.cpp        # Data management
│   ├── ui_renderer.cpp     # UI implementation
│   └── app_controller.cpp  # Controller logic
├── CMakeLists.txt          # Build configuration
└── README.md               # This file
```

## Technical Details

- **C++17** - Uses modern C++ features
- **Cross-platform** - Works on Windows, Linux, and macOS
- **ANSI Escape Codes** - For colors and cursor control
- **JSON Storage** - Simple JSON format for data persistence
- **MVC Pattern** - Clean separation of concerns

## Screenshots

The application features:
- Colorful tabbed interface
- Sidebar with category navigation
- List views with status indicators
- Modal dialogs for editing
- Notification popups
- Help overlay

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and feature requests, please open an issue on the GitHub repository.
