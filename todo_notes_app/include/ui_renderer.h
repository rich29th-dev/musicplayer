#ifndef UI_RENDERER_H
#define UI_RENDERER_H

#ifdef _WIN32
    #include <windows.h>
#endif

#include <string>
#include <vector>
#include <functional>

// Color definitions for terminal
namespace Colors {
    const std::string RESET = "\033[0m";
    const std::string BOLD = "\033[1m";
    const std::string DIM = "\033[2m";
    const std::string UNDERLINE = "\033[4m";
    
    // Foreground colors
    const std::string BLACK = "\033[30m";
    const std::string RED = "\033[31m";
    const std::string GREEN = "\033[32m";
    const std::string YELLOW = "\033[33m";
    const std::string BLUE = "\033[34m";
    const std::string MAGENTA = "\033[35m";
    const std::string CYAN = "\033[36m";
    const std::string WHITE = "\033[37m";
    
    // Bright foreground colors
    const std::string BRIGHT_BLACK = "\033[90m";
    const std::string BRIGHT_RED = "\033[91m";
    const std::string BRIGHT_GREEN = "\033[92m";
    const std::string BRIGHT_YELLOW = "\033[93m";
    const std::string BRIGHT_BLUE = "\033[94m";
    const std::string BRIGHT_MAGENTA = "\033[95m";
    const std::string BRIGHT_CYAN = "\033[96m";
    const std::string BRIGHT_WHITE = "\033[97m";
    
    // Background colors
    const std::string BG_BLACK = "\033[40m";
    const std::string BG_RED = "\033[41m";
    const std::string BG_GREEN = "\033[42m";
    const std::string BG_YELLOW = "\033[43m";
    const std::string BG_BLUE = "\033[44m";
    const std::string BG_MAGENTA = "\033[45m";
    const std::string BG_CYAN = "\033[46m";
    const std::string BG_WHITE = "\033[47m";
}

class UIRenderer {
public:
    static UIRenderer& getInstance();
    
    void initialize();
    void cleanup();
    
    void clearScreen();
    void hideCursor();
    void showCursor();
    void setCursorPosition(int x, int y);
    
    int getTerminalWidth();
    int getTerminalHeight();
    
    // Drawing primitives
    void drawBox(int x, int y, int width, int height, const std::string& color = "");
    void drawLine(int x1, int y1, int x2, int y2, char ch = '-');
    void drawText(int x, int y, const std::string& text, const std::string& color = "", bool bold = false);
    void drawCenteredText(int y, const std::string& text, const std::string& color = "", bool bold = false);
    void drawProgressBar(int x, int y, int width, float percentage, const std::string& color = Colors::GREEN);
    
    // UI Components
    void drawButton(int x, int y, int width, const std::string& label, bool selected = false, bool disabled = false);
    void drawInputField(int x, int y, int width, const std::string& label, const std::string& value = "", bool focused = false);
    void drawCheckbox(int x, int y, const std::string& label, bool checked = false, bool focused = false);
    void drawListItem(int x, int y, int width, const std::string& text, bool selected = false, bool completed = false);
    void drawTabControl(int x, int y, const std::vector<std::string>& tabs, int selectedTab);
    void drawSidebar(const std::vector<std::string>& items, int selectedItem, int x, int y, int width, int height);
    void drawNotification(int x, int y, const std::string& message, const std::string& type = "info");
    
    // Helper functions
    std::string truncateText(const std::string& text, int maxWidth);
    std::string centerText(const std::string& text, int width);
    void enableMouseSupport();
    void disableMouseSupport();
    
private:
    UIRenderer();
    ~UIRenderer();
    UIRenderer(const UIRenderer&) = delete;
    UIRenderer& operator=(const UIRenderer&) = delete;
    
    int terminalWidth;
    int terminalHeight;
    bool mouseEnabled;
    
    void updateTerminalSize();
};

#endif // UI_RENDERER_H
