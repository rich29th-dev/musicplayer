#include "app_controller.h"
#include <iostream>
#include <algorithm>
#include <ctime>
#include <cstring>

#ifdef _WIN32
    #include <conio.h>
    #include <windows.h>
#else
    #include <termios.h>
    #include <unistd.h>
    #include <fcntl.h>
#endif

AppController& AppController::getInstance() {
    static AppController instance;
    return instance;
}

AppController::AppController() 
    : running(false)
    , currentMode(AppMode::TODO_LIST)
    , inputMode(InputMode::NORMAL)
    , selectedTodoIndex(0)
    , selectedNoteIndex(0)
    , selectedCategoryIndex(0)
    , currentTab(0)
    , todoScrollOffset(0)
    , noteScrollOffset(0)
    , isEditingTodo(false)
    , isEditingNote(false)
    , showSearch(false)
    , notificationTimer(0)
    , showHelp(false)
    , dataManager(DataManager::getInstance())
    , uiRenderer(UIRenderer::getInstance()) {
    
    // Initialize current todo and note with default values
    currentTodo = TodoItem{"", "", "", false, 2, "", "Personal", time(nullptr), time(nullptr)};
    currentNote = NoteItem{"", "", "", "Personal", {}, time(nullptr), time(nullptr)};
}

AppController::~AppController() {
}

void AppController::run() {
    running = true;
    uiRenderer.initialize();
    mainLoop();
    uiRenderer.cleanup();
}

void AppController::stop() {
    running = false;
}

void AppController::mainLoop() {
    while (running) {
        render();
        handleInput();
        
        // Decrease notification timer
        if (notificationTimer > 0) {
            notificationTimer--;
        }
    }
}

void AppController::render() {
    uiRenderer.clearScreen();
    
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    // Draw header
    std::string title = "📝 Todo & Notes App";
    uiRenderer.drawCenteredText(1, title, Colors::BRIGHT_CYAN, true);
    uiRenderer.drawLine(1, 2, width - 1, 2, '─');
    
    // Draw tab control
    std::vector<std::string> tabs = {"📋 Todos", "📝 Notes"};
    uiRenderer.drawTabControl(1, 3, tabs, currentTab);
    
    // Draw main content area
    if (currentTab == 0) {
        renderTodoList();
    } else {
        renderNoteList();
    }
    
    // Draw footer/help bar
    int footerY = height - 3;
    uiRenderer.drawLine(1, footerY, width - 1, footerY, '─');
    
    std::string helpText = " [N]ew  [E]dit  [X]Delete  [Q]uit  [H]elp  [TAB]Switch ";
    uiRenderer.drawText(1, footerY + 1, helpText, Colors::BRIGHT_BLACK);
    
    // Draw notification if active
    if (notificationTimer > 0 && !notificationMessage.empty()) {
        uiRenderer.drawNotification(width - 40, 5, notificationMessage, notificationType);
    }
    
    // Draw help popup
    if (showHelp) {
        renderHelpPopup();
    }
    
    uiRenderer.showCursor();
}

void AppController::renderTodoList() {
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    auto& todos = dataManager.getTodos();
    auto& categories = dataManager.getTodoCategories();
    
    // Calculate layout
    int sidebarWidth = 20;
    int listStartX = sidebarWidth + 3;
    int listStartY = 7;
    int listHeight = height - 12;
    int listWidth = width - listStartX - 2;
    
    // Draw sidebar with categories
    uiRenderer.drawSidebar(categories, selectedCategoryIndex, 1, 6, sidebarWidth, listHeight + 2);
    uiRenderer.drawText(2, 5, "Categories", Colors::BRIGHT_CYAN, true);
    
    // Draw todo list header
    std::string header = "  Title                              Priority   Due Date     Status";
    uiRenderer.drawText(listStartX, listStartY - 1, header, Colors::BRIGHT_WHITE, true);
    uiRenderer.drawLine(listStartX, listStartY - 1, listStartX + listWidth - 1, listStartY - 1, '─');
    
    // Draw todos
    int visibleItems = listHeight;
    int startIndex = todoScrollOffset;
    
    for (int i = 0; i < visibleItems && startIndex + i < static_cast<int>(todos.size()); ++i) {
        const auto& todo = todos[startIndex + i];
        bool isSelected = (startIndex + i == selectedTodoIndex);
        
        std::string priorityStr;
        switch (todo.priority) {
            case 3: priorityStr = "🔴 High  "; break;
            case 2: priorityStr = "🟡 Medium"; break;
            case 1: priorityStr = "🟢 Low   "; break;
            default: priorityStr = "         ";
        }
        
        std::string statusStr = todo.completed ? "✓ Done" : "○ Pending";
        std::string statusColor = todo.completed ? Colors::GREEN : Colors::YELLOW;
        
        std::string line = "  ";
        if (isSelected) {
            line += "▶ ";
        } else {
            line += "  ";
        }
        line += uiRenderer.truncateText(todo.title, 30);
        line += "   " + priorityStr;
        line += "   " + uiRenderer.truncateText(todo.dueDate, 10);
        line += "   ";
        
        int y = listStartY + i;
        uiRenderer.drawText(listStartX, y, line, isSelected ? Colors::BRIGHT_WHITE : Colors::WHITE, isSelected);
        uiRenderer.drawText(listStartX + listWidth - 15, y, statusStr, statusColor, false);
    }
    
    // Show message if no todos
    if (todos.empty()) {
        std::string msg = "No todos yet. Press 'N' to create one!";
        uiRenderer.drawCenteredText(listStartY + 5, msg, Colors::BRIGHT_BLACK);
    }
}

void AppController::renderNoteList() {
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    auto& notes = dataManager.getNotes();
    auto& categories = dataManager.getNoteCategories();
    
    // Calculate layout
    int sidebarWidth = 20;
    int listStartX = sidebarWidth + 3;
    int listStartY = 7;
    int listHeight = height - 12;
    int listWidth = width - listStartX - 2;
    
    // Draw sidebar with categories
    uiRenderer.drawSidebar(categories, selectedCategoryIndex, 1, 6, sidebarWidth, listHeight + 2);
    uiRenderer.drawText(2, 5, "Categories", Colors::BRIGHT_CYAN, true);
    
    // Draw note list header
    std::string header = "  Title                              Category     Last Modified";
    uiRenderer.drawText(listStartX, listStartY - 1, header, Colors::BRIGHT_WHITE, true);
    uiRenderer.drawLine(listStartX, listStartY - 1, listStartX + listWidth - 1, listStartY - 1, '─');
    
    // Draw notes
    int visibleItems = listHeight;
    int startIndex = noteScrollOffset;
    
    for (int i = 0; i < visibleItems && startIndex + i < static_cast<int>(notes.size()); ++i) {
        const auto& note = notes[startIndex + i];
        bool isSelected = (startIndex + i == selectedNoteIndex);
        
        std::string line = "  ";
        if (isSelected) {
            line += "▶ ";
        } else {
            line += "  ";
        }
        line += "📄 " + uiRenderer.truncateText(note.title, 28);
        line += "   " + uiRenderer.truncateText(note.category, 12);
        
        // Format last modified date
        char dateStr[20];
        strftime(dateStr, sizeof(dateStr), "%Y-%m-%d", localtime(&note.updatedAt));
        line += "   " + std::string(dateStr);
        
        int y = listStartY + i;
        uiRenderer.drawText(listStartX, y, line, isSelected ? Colors::BRIGHT_WHITE : Colors::WHITE, isSelected);
    }
    
    // Show message if no notes
    if (notes.empty()) {
        std::string msg = "No notes yet. Press 'N' to create one!";
        uiRenderer.drawCenteredText(listStartY + 5, msg, Colors::BRIGHT_BLACK);
    }
}

void AppController::renderTodoDetail() {
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    int formWidth = 60;
    int formHeight = 18;
    int formX = (width - formWidth) / 2;
    int formY = (height - formHeight) / 2;
    
    // Draw form background
    uiRenderer.drawBox(formX, formY, formWidth, formHeight, Colors::BRIGHT_BLACK);
    uiRenderer.drawText(formX + 2, formY, "  ✏️ Edit Todo  ", Colors::BRIGHT_CYAN, true);
    
    // Draw fields
    int fieldX = formX + 2;
    int fieldY = formY + 2;
    
    uiRenderer.drawText(fieldX, fieldY, "Title:", Colors::BRIGHT_WHITE);
    uiRenderer.drawInputField(fieldX, fieldY + 1, formWidth - 4, "", currentTodo.title, isEditingTodo);
    
    fieldY += 4;
    uiRenderer.drawText(fieldX, fieldY, "Description:", Colors::BRIGHT_WHITE);
    uiRenderer.drawInputField(fieldX, fieldY + 1, formWidth - 4, "", currentTodo.description, isEditingTodo);
    
    fieldY += 4;
    uiRenderer.drawText(fieldX, fieldY, "Priority:", Colors::BRIGHT_WHITE);
    std::string priorityStr;
    switch (currentTodo.priority) {
        case 3: priorityStr = "🔴 High  "; break;
        case 2: priorityStr = "🟡 Medium"; break;
        case 1: priorityStr = "🟢 Low   "; break;
    }
    uiRenderer.drawText(fieldX + 12, fieldY, priorityStr, Colors::YELLOW);
    
    fieldY += 2;
    uiRenderer.drawText(fieldX, fieldY, "Due Date:", Colors::BRIGHT_WHITE);
    uiRenderer.drawInputField(fieldX + 12, fieldY - 1, 15, "", currentTodo.dueDate, isEditingTodo);
    
    fieldY += 3;
    uiRenderer.drawCheckbox(fieldX, fieldY, "Completed", currentTodo.completed, isEditingTodo);
    
    fieldY += 3;
    std::string saveBtn = isEditingTodo ? "💾 Save (S)" : "✏️ Edit (E)";
    std::string cancelBtn = "❌ Cancel (C)";
    uiRenderer.drawButton(formX + 5, formY + formHeight - 4, 15, saveBtn, false, !isEditingTodo);
    uiRenderer.drawButton(formX + formWidth - 20, formY + formHeight - 4, 15, cancelBtn, false, false);
}

void AppController::renderNoteDetail() {
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    int formWidth = 70;
    int formHeight = 22;
    int formX = (width - formWidth) / 2;
    int formY = (height - formHeight) / 2;
    
    // Draw form background
    uiRenderer.drawBox(formX, formY, formWidth, formHeight, Colors::BRIGHT_BLACK);
    uiRenderer.drawText(formX + 2, formY, "  📝 Edit Note  ", Colors::BRIGHT_MAGENTA, true);
    
    // Draw fields
    int fieldX = formX + 2;
    int fieldY = formY + 2;
    
    uiRenderer.drawText(fieldX, fieldY, "Title:", Colors::BRIGHT_WHITE);
    uiRenderer.drawInputField(fieldX, fieldY + 1, formWidth - 4, "", currentNote.title, isEditingNote);
    
    fieldY += 4;
    uiRenderer.drawText(fieldX, fieldY, "Content:", Colors::BRIGHT_WHITE);
    
    // Draw content box
    uiRenderer.drawBox(fieldX, fieldY + 1, formWidth - 4, 12, "");
    int contentY = fieldY + 2;
    
    // Display note content (simplified - just first few lines)
    std::string contentPreview = currentNote.content;
    if (contentPreview.length() > 100) {
        contentPreview = contentPreview.substr(0, 100) + "...";
    }
    uiRenderer.drawText(fieldX + 1, contentY, contentPreview, Colors::WHITE);
    
    fieldY += 15;
    std::string saveBtn = isEditingNote ? "💾 Save (S)" : "✏️ Edit (E)";
    std::string cancelBtn = "❌ Cancel (C)";
    uiRenderer.drawButton(formX + 5, formY + formHeight - 4, 15, saveBtn, false, !isEditingNote);
    uiRenderer.drawButton(formX + formWidth - 20, formY + formHeight - 4, 15, cancelBtn, false, false);
}

void AppController::renderSettings() {
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    uiRenderer.drawCenteredText(10, "⚙️ Settings", Colors::BRIGHT_YELLOW, true);
    uiRenderer.drawCenteredText(12, "Settings panel coming soon...", Colors::BRIGHT_BLACK);
}

void AppController::renderHelpPopup() {
    int width = uiRenderer.getTerminalWidth();
    int height = uiRenderer.getTerminalHeight();
    
    int popupWidth = 50;
    int popupHeight = 16;
    int popupX = (width - popupWidth) / 2;
    int popupY = (height - popupHeight) / 2;
    
    uiRenderer.drawBox(popupX, popupY, popupWidth, popupHeight, Colors::BRIGHT_BLUE);
    uiRenderer.drawCenteredText(popupY + 1, "📖 Keyboard Shortcuts", Colors::BRIGHT_WHITE, true);
    uiRenderer.drawLine(popupX + 1, popupY + 2, popupX + popupWidth - 2, popupY + 2, '─');
    
    std::vector<std::string> shortcuts = {
        "N - New item",
        "E - Edit selected item",
        "X - Delete selected item",
        "S - Save changes",
        "TAB - Switch between tabs",
        "↑/↓ - Navigate list",
        "Q - Quit application",
        "H - Toggle this help"
    };
    
    for (size_t i = 0; i < shortcuts.size(); ++i) {
        uiRenderer.drawText(popupX + 2, popupY + 4 + i, shortcuts[i], Colors::WHITE);
    }
    
    uiRenderer.drawCenteredText(popupY + popupHeight - 2, "Press H or ESC to close", Colors::BRIGHT_BLACK);
}

void AppController::handleInput() {
#ifdef _WIN32
    if (_kbhit()) {
        int key = _getch();
        if (key == 224 || key == 0) {
            key = _getch();
            switch (key) {
                case 72: handleGlobalInput('U'); break; // Up arrow
                case 80: handleGlobalInput('D'); break; // Down arrow
                case 75: handleGlobalInput('L'); break; // Left arrow
                case 77: handleGlobalInput('R'); break; // Right arrow
            }
        } else {
            handleGlobalInput(static_cast<char>(key));
        }
    }
#else
    struct termios oldt, newt;
    tcgetattr(STDIN_FILENO, &oldt);
    newt = oldt;
    newt.c_lflag &= ~(ICANON | ECHO);
    tcsetattr(STDIN_FILENO, TCSANOW, &newt);
    
    char ch;
    if (read(STDIN_FILENO, &ch, 1) > 0) {
        if (ch == 27) {
            char esc1, esc2;
            if (read(STDIN_FILENO, &esc1, 1) > 0 && esc1 == '[') {
                if (read(STDIN_FILENO, &esc2, 1) > 0) {
                    switch (esc2) {
                        case 'A': handleGlobalInput('U'); break; // Up
                        case 'B': handleGlobalInput('D'); break; // Down
                        case 'C': handleGlobalInput('R'); break; // Right
                        case 'D': handleGlobalInput('L'); break; // Left
                    }
                }
            } else {
                handleGlobalInput(27); // ESC
            }
        } else {
            handleGlobalInput(ch);
        }
    }
    
    tcsetattr(STDIN_FILENO, TCSANOW, &oldt);
#endif
}

void AppController::handleGlobalInput(char key) {
    if (showHelp) {
        if (key == 'h' || key == 'H' || key == 27) {
            showHelp = false;
        }
        return;
    }
    
    // Global shortcuts
    switch (key) {
        case 'q':
        case 'Q':
            running = false;
            break;
        case 'h':
        case 'H':
            showHelp = !showHelp;
            break;
        case '\t':
            currentTab = 1 - currentTab;
            selectedTodoIndex = 0;
            selectedNoteIndex = 0;
            break;
        case 'n':
        case 'N':
            if (currentTab == 0) {
                newTodo();
            } else {
                newNote();
            }
            break;
        case 'u': // Up arrow
            if (currentTab == 0) {
                if (selectedTodoIndex > 0) selectedTodoIndex--;
                if (selectedTodoIndex < todoScrollOffset) todoScrollOffset = selectedTodoIndex;
            } else {
                if (selectedNoteIndex > 0) selectedNoteIndex--;
                if (selectedNoteIndex < noteScrollOffset) noteScrollOffset = selectedNoteIndex;
            }
            break;
        case 'd': // Down arrow
            if (currentTab == 0) {
                auto& todos = dataManager.getTodos();
                if (selectedTodoIndex < static_cast<int>(todos.size()) - 1) selectedTodoIndex++;
            } else {
                auto& notes = dataManager.getNotes();
                if (selectedNoteIndex < static_cast<int>(notes.size()) - 1) selectedNoteIndex++;
            }
            break;
        case 'e':
        case 'E':
            if (currentTab == 0) {
                auto& todos = dataManager.getTodos();
                if (!todos.empty() && selectedTodoIndex < static_cast<int>(todos.size())) {
                    currentTodo = todos[selectedTodoIndex];
                    isEditingTodo = true;
                }
            } else {
                auto& notes = dataManager.getNotes();
                if (!notes.empty() && selectedNoteIndex < static_cast<int>(notes.size())) {
                    currentNote = notes[selectedNoteIndex];
                    isEditingNote = true;
                }
            }
            break;
        case 'x':
        case 'X':
            if (currentTab == 0) {
                deleteSelectedTodo();
            } else {
                deleteSelectedNote();
            }
            break;
    }
}

void AppController::newTodo() {
    currentTodo = TodoItem{
        dataManager.generatePublicId(),
        "New Todo",
        "",
        false,
        2,
        "",
        "Personal",
        time(nullptr),
        time(nullptr)
    };
    isEditingTodo = true;
}

void AppController::newNote() {
    currentNote = NoteItem{
        dataManager.generatePublicId(),
        "New Note",
        "",
        "Personal",
        {},
        time(nullptr),
        time(nullptr)
    };
    isEditingNote = true;
}

void AppController::deleteSelectedTodo() {
    auto& todos = dataManager.getTodos();
    if (!todos.empty() && selectedTodoIndex < static_cast<int>(todos.size())) {
        std::string id = todos[selectedTodoIndex].id;
        dataManager.deleteTodo(id);
        notificationMessage = "Todo deleted successfully!";
        notificationType = "success";
        notificationTimer = 30;
        
        if (selectedTodoIndex >= static_cast<int>(todos.size()) - 1) {
            selectedTodoIndex = std::max(0, static_cast<int>(todos.size()) - 1);
        }
    }
}

void AppController::deleteSelectedNote() {
    auto& notes = dataManager.getNotes();
    if (!notes.empty() && selectedNoteIndex < static_cast<int>(notes.size())) {
        std::string id = notes[selectedNoteIndex].id;
        dataManager.deleteNote(id);
        notificationMessage = "Note deleted successfully!";
        notificationType = "success";
        notificationTimer = 30;
        
        if (selectedNoteIndex >= static_cast<int>(notes.size()) - 1) {
            selectedNoteIndex = std::max(0, static_cast<int>(notes.size()) - 1);
        }
    }
}

void AppController::toggleTodoComplete() {
    auto& todos = dataManager.getTodos();
    if (!todos.empty() && selectedTodoIndex < static_cast<int>(todos.size())) {
        todos[selectedTodoIndex].completed = !todos[selectedTodoIndex].completed;
        todos[selectedTodoIndex].updatedAt = time(nullptr);
        dataManager.saveToDisk();
        
        std::string msg = todos[selectedTodoIndex].completed ? "Todo completed!" : "Todo reopened";
        notificationMessage = msg;
        notificationType = "success";
        notificationTimer = 30;
    }
}

void AppController::saveCurrentTodo() {
    if (currentTodo.id.empty()) {
        currentTodo.id = dataManager.generatePublicId();
        currentTodo.createdAt = time(nullptr);
        dataManager.addTodo(currentTodo);
        notificationMessage = "Todo created successfully!";
    } else {
        currentTodo.updatedAt = time(nullptr);
        dataManager.updateTodo(currentTodo);
        notificationMessage = "Todo saved successfully!";
    }
    notificationType = "success";
    notificationTimer = 30;
    isEditingTodo = false;
}

void AppController::saveCurrentNote() {
    if (currentNote.id.empty()) {
        currentNote.id = dataManager.generatePublicId();
        currentNote.createdAt = time(nullptr);
        dataManager.addNote(currentNote);
        notificationMessage = "Note created successfully!";
    } else {
        currentNote.updatedAt = time(nullptr);
        dataManager.updateNote(currentNote);
        notificationMessage = "Note saved successfully!";
    }
    notificationType = "success";
    notificationTimer = 30;
    isEditingNote = false;
}
