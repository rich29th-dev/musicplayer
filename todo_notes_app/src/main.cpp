#include "app_controller.h"
#include <iostream>

int main() {
    try {
        std::cout << "Starting Todo & Notes App..." << std::endl;
        
        auto& app = AppController::getInstance();
        app.run();
        
        std::cout << "\nApplication closed successfully." << std::endl;
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    } catch (...) {
        std::cerr << "Unknown error occurred." << std::endl;
        return 1;
    }
}
