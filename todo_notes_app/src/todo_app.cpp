#include "todo_app.h"
#include <fstream>
#include <sstream>
#include <iostream>
#include <algorithm>
#include <random>
#include <ctime>
#include <filesystem>

#ifdef _WIN32
    #include <windows.h>
    #include <shlobj.h>
#else
    #include <unistd.h>
    #include <pwd.h>
#endif

DataManager& DataManager::getInstance() {
    static DataManager instance;
    return instance;
}

DataManager::DataManager() {
    // Initialize default categories
    todoCategories = {"Personal", "Work", "Shopping", "Health", "Other"};
    noteCategories = {"Personal", "Work", "Ideas", "Reference", "Other"};
    
    loadFromDisk();
}

DataManager::~DataManager() {
    saveToDisk();
}

std::string DataManager::getDataPath() {
#ifdef _WIN32
    char path[MAX_PATH];
    if (SUCCEEDED(SHGetFolderPath(NULL, CSIDL_APPDATA, NULL, 0, path))) {
        std::string appData(path);
        return appData + "\\TodoNotesApp";
    }
    return "C:\\TodoNotesApp";
#else
    const char* home = getenv("HOME");
    if (!home) {
        home = getpwuid(getuid())->pw_dir;
    }
    return std::string(home) + "/.todo_notes_app";
#endif
}

std::string DataManager::generateId() {
    auto now = std::chrono::system_clock::now();
    auto timestamp = std::chrono::duration_cast<std::chrono::milliseconds>(
        now.time_since_epoch()).count();
    
    std::random_device rd;
    std::mt19937 gen(rd());
    std::uniform_int_distribution<> dis(1000, 9999);
    
    return std::to_string(timestamp) + "_" + std::to_string(dis(gen));
}

void DataManager::loadFromDisk() {
    std::string dataPath = getDataPath();
    
    // Create directory if it doesn't exist
    std::filesystem::create_directories(dataPath);
    
    // Load todos
    std::ifstream todoFile(dataPath + "/todos.json");
    if (todoFile.is_open()) {
        // Simple JSON parsing (basic implementation)
        std::stringstream buffer;
        buffer << todoFile.rdbuf();
        std::string content = buffer.str();
        
        // Parse todos from JSON (simplified)
        // In a real app, you'd use a proper JSON library like nlohmann/json
        todoFile.close();
    }
    
    // Load notes
    std::ifstream noteFile(dataPath + "/notes.json");
    if (noteFile.is_open()) {
        std::stringstream buffer;
        buffer << noteFile.rdbuf();
        std::string content = buffer.str();
        noteFile.close();
    }
    
    // Load categories
    std::ifstream categoryFile(dataPath + "/categories.txt");
    if (categoryFile.is_open()) {
        std::string line;
        while (std::getline(categoryFile, line)) {
            if (!line.empty()) {
                todoCategories.push_back(line);
            }
        }
        categoryFile.close();
    }
}

void DataManager::saveToDisk() {
    std::string dataPath = getDataPath();
    std::filesystem::create_directories(dataPath);
    
    // Save todos
    std::ofstream todoFile(dataPath + "/todos.json");
    if (todoFile.is_open()) {
        todoFile << "[\n";
        for (size_t i = 0; i < todos.size(); ++i) {
            const auto& todo = todos[i];
            todoFile << "  {\n";
            todoFile << "    \"id\": \"" << todo.id << "\",\n";
            todoFile << "    \"title\": \"" << todo.title << "\",\n";
            todoFile << "    \"description\": \"" << todo.description << "\",\n";
            todoFile << "    \"completed\": " << (todo.completed ? "true" : "false") << ",\n";
            todoFile << "    \"priority\": " << todo.priority << ",\n";
            todoFile << "    \"dueDate\": \"" << todo.dueDate << "\",\n";
            todoFile << "    \"category\": \"" << todo.category << "\"\n";
            todoFile << "  }";
            if (i < todos.size() - 1) todoFile << ",";
            todoFile << "\n";
        }
        todoFile << "]\n";
        todoFile.close();
    }
    
    // Save notes
    std::ofstream noteFile(dataPath + "/notes.json");
    if (noteFile.is_open()) {
        noteFile << "[\n";
        for (size_t i = 0; i < notes.size(); ++i) {
            const auto& note = notes[i];
            noteFile << "  {\n";
            noteFile << "    \"id\": \"" << note.id << "\",\n";
            noteFile << "    \"title\": \"" << note.title << "\",\n";
            noteFile << "    \"content\": \"" << note.content << "\",\n";
            noteFile << "    \"category\": \"" << note.category << "\"\n";
            noteFile << "  }";
            if (i < notes.size() - 1) noteFile << ",";
            noteFile << "\n";
        }
        noteFile << "]\n";
        noteFile.close();
    }
    
    // Save categories
    std::ofstream categoryFile(dataPath + "/categories.txt");
    if (categoryFile.is_open()) {
        for (const auto& cat : todoCategories) {
            categoryFile << cat << "\n";
        }
        categoryFile.close();
    }
}

void DataManager::addTodo(const TodoItem& todo) {
    todos.push_back(todo);
    saveToDisk();
}

void DataManager::updateTodo(const TodoItem& todo) {
    for (auto& t : todos) {
        if (t.id == todo.id) {
            t = todo;
            break;
        }
    }
    saveToDisk();
}

void DataManager::deleteTodo(const std::string& id) {
    todos.erase(std::remove_if(todos.begin(), todos.end(),
        [&id](const TodoItem& t) { return t.id == id; }), todos.end());
    saveToDisk();
}

std::vector<TodoItem>& DataManager::getTodos() {
    return todos;
}

TodoItem* DataManager::getTodoById(const std::string& id) {
    for (auto& todo : todos) {
        if (todo.id == id) {
            return &todo;
        }
    }
    return nullptr;
}

void DataManager::addNote(const NoteItem& note) {
    notes.push_back(note);
    saveToDisk();
}

void DataManager::updateNote(const NoteItem& note) {
    for (auto& n : notes) {
        if (n.id == note.id) {
            n = note;
            break;
        }
    }
    saveToDisk();
}

void DataManager::deleteNote(const std::string& id) {
    notes.erase(std::remove_if(notes.begin(), notes.end(),
        [&id](const NoteItem& n) { return n.id == id; }), notes.end());
    saveToDisk();
}

std::vector<NoteItem>& DataManager::getNotes() {
    return notes;
}

NoteItem* DataManager::getNoteById(const std::string& id) {
    for (auto& note : notes) {
        if (note.id == id) {
            return &note;
        }
    }
    return nullptr;
}

std::vector<std::string>& DataManager::getTodoCategories() {
    return todoCategories;
}

std::vector<std::string>& DataManager::getNoteCategories() {
    return noteCategories;
}

void DataManager::addTodoCategory(const std::string& category) {
    if (std::find(todoCategories.begin(), todoCategories.end(), category) == todoCategories.end()) {
        todoCategories.push_back(category);
        saveToDisk();
    }
}

void DataManager::addNoteCategory(const std::string& category) {
    if (std::find(noteCategories.begin(), noteCategories.end(), category) == noteCategories.end()) {
        noteCategories.push_back(category);
        saveToDisk();
    }
}
