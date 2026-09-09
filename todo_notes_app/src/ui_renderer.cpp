#include "ui_renderer.h"
#include <iostream>
#include <cstring>

#ifdef _WIN32
    #include <windows.h>
#else
    #include <sys/ioctl.h>
    #include <unistd.h>
    #include <termios.h>
#endif

UIRenderer& UIRenderer::getInstance() {
    static UIRenderer instance;
    return instance;
}

UIRenderer::UIRenderer() : terminalWidth(80), terminalHeight(24), mouseEnabled(false) {
}

UIRenderer::~UIRenderer() {
    cleanup();
}

void UIRenderer::initialize() {
    updateTerminalSize();
    hideCursor();
    clearScreen();
    
#ifdef _WIN32
    // Enable ANSI escape sequences on Windows 10+
    HANDLE hOut = GetStdHandle(STD_OUTPUT_HANDLE);
    if (hOut != INVALID_HANDLE_VALUE) {
        DWORD dwMode = 0;
        if (GetConsoleMode(hOut, &dwMode)) {
            dwMode |= ENABLE_VIRTUAL_TERMINAL_PROCESSING;
            SetConsoleMode(hOut, dwMode);
        }
    }
#endif
}

void UIRenderer::cleanup() {
    showCursor();
    disableMouseSupport();
    std::cout << Colors::RESET;
    std::cout.flush();
}

void UIRenderer::clearScreen() {
    std::cout << "\033[2J\033[H";
    std::cout.flush();
}

void UIRenderer::hideCursor() {
    std::cout << "\033[?25l";
    std::cout.flush();
}

void UIRenderer::showCursor() {
    std::cout << "\033[?25h";
    std::cout.flush();
}

void UIRenderer::setCursorPosition(int x, int y) {
    std::cout << "\033[" << y << ";" << x << "H";
    std::cout.flush();
}

int UIRenderer::getTerminalWidth() {
    updateTerminalSize();
    return terminalWidth;
}

int UIRenderer::getTerminalHeight() {
    updateTerminalSize();
    return terminalHeight;
}

void UIRenderer::updateTerminalSize() {
#ifdef _WIN32
    CONSOLE_SCREEN_BUFFER_INFO csbi;
    if (GetConsoleScreenBufferInfo(GetStdHandle(STD_OUTPUT_HANDLE), &csbi)) {
        terminalWidth = csbi.srWindow.Right - csbi.srWindow.Left + 1;
        terminalHeight = csbi.srWindow.Bottom - csbi.srWindow.Top + 1;
    }
#else
    struct winsize w;
    if (ioctl(STDOUT_FILENO, TIOCGWINSZ, &w) == 0) {
        terminalWidth = w.ws_col;
        terminalHeight = w.ws_row;
    }
#endif
}

void UIRenderer::drawBox(int x, int y, int width, int height, const std::string& color) {
    if (!color.empty()) {
        std::cout << color;
    }
    
    // Draw top border
    setCursorPosition(x, y);
    std::cout << "╔";
    for (int i = 0; i < width - 2; ++i) {
        std::cout << "═";
    }
    std::cout << "╗";
    
    // Draw middle rows
    for (int row = 1; row < height - 1; ++row) {
        setCursorPosition(x, y + row);
        std::cout << "║";
        for (int i = 0; i < width - 2; ++i) {
            std::cout << " ";
        }
        std::cout << "║";
    }
    
    // Draw bottom border
    setCursorPosition(x, y + height - 1);
    std::cout << "╚";
    for (int i = 0; i < width - 2; ++i) {
        std::cout << "═";
    }
    std::cout << "╝";
    
    if (!color.empty()) {
        std::cout << Colors::RESET;
    }
    std::cout.flush();
}

void UIRenderer::drawLine(int x1, int y1, int x2, int y2, char ch) {
    if (y1 == y2) {
        // Horizontal line
        setCursorPosition(x1, y1);
        for (int i = x1; i <= x2; ++i) {
            std::cout << ch;
        }
    } else if (x1 == x2) {
        // Vertical line
        for (int i = y1; i <= y2; ++i) {
            setCursorPosition(x1, i);
            std::cout << ch;
        }
    }
    std::cout.flush();
}

void UIRenderer::drawText(int x, int y, const std::string& text, const std::string& color, bool bold) {
    setCursorPosition(x, y);
    if (!color.empty()) {
        std::cout << color;
    }
    if (bold) {
        std::cout << Colors::BOLD;
    }
    std::cout << text;
    if (!color.empty() || bold) {
        std::cout << Colors::RESET;
    }
    std::cout.flush();
}

void UIRenderer::drawCenteredText(int y, const std::string& text, const std::string& color, bool bold) {
    int x = (terminalWidth - text.length()) / 2;
    if (x < 1) x = 1;
    drawText(x, y, text, color, bold);
}

void UIRenderer::drawProgressBar(int x, int y, int width, float percentage, const std::string& color) {
    setCursorPosition(x, y);
    std::cout << "[";
    
    int filledWidth = static_cast<int>((percentage / 100.0f) * (width - 2));
    if (filledWidth < 0) filledWidth = 0;
    if (filledWidth > width - 2) filledWidth = width - 2;
    
    if (!color.empty()) {
        std::cout << color;
    }
    
    for (int i = 0; i < filledWidth; ++i) {
        std::cout << "█";
    }
    
    std::cout << Colors::RESET;
    
    for (int i = filledWidth; i < width - 2; ++i) {
        std::cout << "░";
    }
    
    std::cout << "]";
    std::cout.flush();
}

void UIRenderer::drawButton(int x, int y, int width, const std::string& label, bool selected, bool disabled) {
    std::string bgColor = selected ? Colors::BG_BLUE : Colors::BG_BLACK;
    std::string fgColor = disabled ? Colors::BRIGHT_BLACK : (selected ? Colors::BRIGHT_WHITE : Colors::WHITE);
    std::string style = disabled ? "" : Colors::BOLD;
    
    setCursorPosition(x, y);
    std::cout << bgColor << fgColor << style;
    
    std::cout << "┌";
    for (int i = 0; i < width - 2; ++i) std::cout << "─";
    std::cout << "┐";
    
    setCursorPosition(x, y + 1);
    std::cout << "│";
    std::string centeredLabel = centerText(label, width - 2);
    std::cout << centeredLabel;
    std::cout << "│";
    
    setCursorPosition(x, y + 2);
    std::cout << "└";
    for (int i = 0; i < width - 2; ++i) std::cout << "─";
    std::cout << "┘";
    
    std::cout << Colors::RESET;
    std::cout.flush();
}

void UIRenderer::drawInputField(int x, int y, int width, const std::string& label, const std::string& value, bool focused) {
    std::string borderColor = focused ? Colors::BRIGHT_CYAN : Colors::BRIGHT_BLACK;
    
    setCursorPosition(x, y);
    std::cout << borderColor << "┌";
    for (int i = 0; i < width - 2; ++i) std::cout << "─";
    std::cout << "┐" << Colors::RESET;
    
    setCursorPosition(x, y + 1);
    std::cout << borderColor << "│" << Colors::RESET;
    
    std::string displayValue = value;
    if (displayValue.length() > static_cast<size_t>(width - 4)) {
        displayValue = displayValue.substr(0, width - 4);
    }
    
    std::string labelText = label + ": " + displayValue;
    if (focused) {
        std::cout << Colors::BRIGHT_CYAN << labelText << Colors::RESET;
    } else {
        std::cout << labelText;
    }
    
    int padding = width - 3 - labelText.length();
    for (int i = 0; i < padding; ++i) std::cout << " ";
    
    std::cout << borderColor << "│" << Colors::RESET;
    
    setCursorPosition(x, y + 2);
    std::cout << borderColor << "└";
    for (int i = 0; i < width - 2; ++i) std::cout << "─";
    std::cout << "┘" << Colors::RESET;
    
    std::cout.flush();
}

void UIRenderer::drawCheckbox(int x, int y, const std::string& label, bool checked, bool focused) {
    std::string checkboxColor = focused ? Colors::BRIGHT_GREEN : Colors::GREEN;
    std::string textColor = focused ? Colors::BOLD : "";
    
    setCursorPosition(x, y);
    std::cout << checkboxColor << "[" << (checked ? "✓" : " ") << "]" << Colors::RESET;
    std::cout << textColor << " " << label << Colors::RESET;
    std::cout.flush();
}

void UIRenderer::drawListItem(int x, int y, int width, const std::string& text, bool selected, bool completed) {
    std::string bgColor = selected ? Colors::BG_BLUE : "";
    std::string textColor = completed ? Colors::BRIGHT_BLACK : Colors::WHITE;
    std::string prefix = completed ? "☑ " : "☐ ";
    
    setCursorPosition(x, y);
    std::cout << bgColor;
    
    std::string displayText = truncateText(prefix + text, width - 2);
    std::cout << " " << textColor << displayText << Colors::RESET;
    
    int padding = width - 2 - displayText.length();
    for (int i = 0; i < padding; ++i) {
        std::cout << " ";
    }
    
    std::cout.flush();
}

void UIRenderer::drawTabControl(int x, int y, const std::vector<std::string>& tabs, int selectedTab) {
    int tabWidth = 15;
    int totalWidth = tabs.size() * tabWidth;
    int startX = x + (terminalWidth - totalWidth) / 2;
    
    for (size_t i = 0; i < tabs.size(); ++i) {
        int tabX = startX + i * tabWidth;
        bool isSelected = (static_cast<int>(i) == selectedTab);
        
        std::string bgColor = isSelected ? Colors::BG_BLUE : Colors::BG_BLACK;
        std::string fgColor = isSelected ? Colors::BRIGHT_WHITE : Colors::BRIGHT_BLACK;
        
        setCursorPosition(tabX, y);
        std::cout << bgColor << fgColor << "┌";
        for (int j = 0; j < tabWidth - 2; ++j) std::cout << "─";
        std::cout << "┐";
        
        setCursorPosition(tabX, y + 1);
        std::cout << "│";
        std::string centeredTab = centerText(tabs[i], tabWidth - 2);
        std::cout << centeredTab;
        std::cout << "│";
        
        setCursorPosition(tabX, y + 2);
        std::cout << "└";
        for (int j = 0; j < tabWidth - 2; ++j) std::cout << "─";
        std::cout << "┘";
    }
    
    std::cout << Colors::RESET;
    std::cout.flush();
}

void UIRenderer::drawSidebar(const std::vector<std::string>& items, int selectedItem, int x, int y, int width, int height) {
    // Draw sidebar background
    drawBox(x, y, width, height, Colors::BRIGHT_BLACK);
    
    // Draw items
    for (size_t i = 0; i < items.size() && i < static_cast<size_t>(height - 2); ++i) {
        bool isSelected = (static_cast<int>(i) == selectedItem);
        std::string itemBg = isSelected ? Colors::BG_BLUE : "";
        std::string itemFg = isSelected ? Colors::BRIGHT_WHITE : Colors::WHITE;
        
        setCursorPosition(x + 1, y + 1 + i);
        std::cout << itemBg << itemFg << " ";
        
        std::string displayItem = truncateText(items[i], width - 4);
        std::cout << displayItem;
        
        int padding = width - 3 - displayItem.length();
        for (int j = 0; j < padding; ++j) {
            std::cout << " ";
        }
        
        std::cout << Colors::RESET;
    }
}

void UIRenderer::drawNotification(int x, int y, const std::string& message, const std::string& type) {
    std::string bgColor, fgColor;
    
    if (type == "success") {
        bgColor = Colors::BG_GREEN;
        fgColor = Colors::BLACK;
    } else if (type == "error") {
        bgColor = Colors::BG_RED;
        fgColor = Colors::WHITE;
    } else if (type == "warning") {
        bgColor = Colors::BG_YELLOW;
        fgColor = Colors::BLACK;
    } else {
        bgColor = Colors::BG_BLUE;
        fgColor = Colors::WHITE;
    }
    
    int width = message.length() + 4;
    int height = 3;
    
    setCursorPosition(x, y);
    std::cout << bgColor << fgColor << "┌";
    for (int i = 0; i < width - 2; ++i) std::cout << "─";
    std::cout << "┐";
    
    setCursorPosition(x, y + 1);
    std::cout << "│ " << message << " │";
    
    setCursorPosition(x, y + 2);
    std::cout << "└";
    for (int i = 0; i < width - 2; ++i) std::cout << "─";
    std::cout << "┘";
    
    std::cout << Colors::RESET;
    std::cout.flush();
}

std::string UIRenderer::truncateText(const std::string& text, int maxWidth) {
    if (static_cast<int>(text.length()) <= maxWidth) {
        return text;
    }
    if (maxWidth <= 3) {
        return text.substr(0, maxWidth);
    }
    return text.substr(0, maxWidth - 3) + "...";
}

std::string UIRenderer::centerText(const std::string& text, int width) {
    if (static_cast<int>(text.length()) >= width) {
        return text.substr(0, width);
    }
    
    int padding = (width - text.length()) / 2;
    std::string result(padding, ' ');
    result += text;
    
    while (result.length() < static_cast<size_t>(width)) {
        result += " ";
    }
    
    return result;
}

void UIRenderer::enableMouseSupport() {
    std::cout << "\033[?1000h";
    std::cout.flush();
    mouseEnabled = true;
}

void UIRenderer::disableMouseSupport() {
    std::cout << "\033[?1000l";
    std::cout.flush();
    mouseEnabled = false;
}
