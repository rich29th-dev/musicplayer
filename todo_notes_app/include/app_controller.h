#ifndef APP_CONTROLLER_H
#define APP_CONTROLLER_H

#include "todo_app.h"
#include "ui_renderer.h"
#include <functional>
#include <memory>

enum class AppMode {
    TODO_LIST,
    NOTES_LIST,
    TODO_DETAIL,
    NOTE_DETAIL,
    SETTINGS
};

enum class InputMode {
    NORMAL,
    INSERT,
    SEARCH
};

class AppController {
public:
    static AppController& getInstance();
    
    void run();
    void stop();
    
private:
    AppController();
    ~AppController();
    AppController(const AppController&) = delete;
    AppController& operator=(const AppController&) = delete;
    
    // Main loop
    void mainLoop();
    void handleInput();
    void render();
    
    // Render functions for different views
    void renderMainView();
    void renderTodoList();
    void renderNoteList();
    void renderTodoDetail();
    void renderNoteDetail();
    void renderSettings();
    void renderHelpPopup();
    
    // Input handlers
    void handleGlobalInput(char key);
    void handleTodoListInput(char key);
    void handleNoteListInput(char key);
    void handleTodoDetailInput(char key);
    void handleNoteDetailInput(char key);
    
    // Actions
    void newTodo();
    void newNote();
    void deleteSelectedTodo();
    void deleteSelectedNote();
    void toggleTodoComplete();
    void saveCurrentTodo();
    void saveCurrentNote();
    
    // State
    bool running;
    AppMode currentMode;
    InputMode inputMode;
    
    // Selection state
    int selectedTodoIndex;
    int selectedNoteIndex;
    int selectedCategoryIndex;
    int currentTab; // 0 = Todos, 1 = Notes
    
    // Scroll state
    int todoScrollOffset;
    int noteScrollOffset;
    
    // Current editing items
    TodoItem currentTodo;
    NoteItem currentNote;
    bool isEditingTodo;
    bool isEditingNote;
    
    // Search
    std::string searchQuery;
    bool showSearch;
    
    // Notifications
    std::string notificationMessage;
    std::string notificationType;
    int notificationTimer;
    
    // Help popup
    bool showHelp;
    
    DataManager& dataManager;
    UIRenderer& uiRenderer;
};

#endif // APP_CONTROLLER_H
