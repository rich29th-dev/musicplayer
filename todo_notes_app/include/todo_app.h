#ifndef TODO_APP_H
#define TODO_APP_H

#include <string>
#include <vector>
#include <chrono>

struct TodoItem {
    std::string id;
    std::string title;
    std::string description;
    bool completed;
    int priority; // 1=Low, 2=Medium, 3=High
    std::string dueDate;
    std::string category;
    std::time_t createdAt;
    std::time_t updatedAt;
};

struct NoteItem {
    std::string id;
    std::string title;
    std::string content;
    std::string category;
    std::vector<std::string> tags;
    std::time_t createdAt;
    std::time_t updatedAt;
};

class DataManager {
public:
    static DataManager& getInstance();
    
    void loadFromDisk();
    void saveToDisk();
    
    // Todo operations
    void addTodo(const TodoItem& todo);
    void updateTodo(const TodoItem& todo);
    void deleteTodo(const std::string& id);
    std::vector<TodoItem>& getTodos();
    TodoItem* getTodoById(const std::string& id);
    
    // Note operations
    void addNote(const NoteItem& note);
    void updateNote(const NoteItem& note);
    void deleteNote(const std::string& id);
    std::vector<NoteItem>& getNotes();
    NoteItem* getNoteById(const std::string& id);
    
    // Categories
    std::vector<std::string>& getTodoCategories();
    std::vector<std::string>& getNoteCategories();
    void addTodoCategory(const std::string& category);
    void addNoteCategory(const std::string& category);

private:
    DataManager();
    ~DataManager();
    DataManager(const DataManager&) = delete;
    DataManager& operator=(const DataManager&) = delete;
    
    std::vector<TodoItem> todos;
    std::vector<NoteItem> notes;
    std::vector<std::string> todoCategories;
    std::vector<std::string> noteCategories;
    
    std::string generateId();
    std::string getDataPath();
    
public:
    // Make generateId public for AppController to use
    std::string generatePublicId() { return generateId(); }
};

#endif // TODO_APP_H
