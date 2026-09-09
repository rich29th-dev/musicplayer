cmake_minimum_required(VERSION 3.10)
project(TodoNotesApp VERSION 1.0.0 LANGUAGES CXX)

# Set C++ standard
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Add executable
add_executable(todo_notes_app
    src/main.cpp
    src/todo_app.cpp
    src/ui_renderer.cpp
    src/app_controller.cpp
)

# Include directories
target_include_directories(todo_notes_app PRIVATE
    ${CMAKE_SOURCE_DIR}/include
)

# Platform-specific settings
if(WIN32)
    # Windows specific settings
    target_link_libraries(todo_notes_app PRIVATE shell32)
    target_compile_definitions(todo_notes_app PRIVATE _WIN32_WINNT=0x0A00)
else()
    # Unix/Linux specific settings
    find_package(Threads REQUIRED)
    target_link_libraries(todo_notes_app PRIVATE Threads::Threads)
    
    # Check for filesystem support
    include(CheckCXXSourceCompiles)
    check_cxx_source_compiles("
        #include <filesystem>
        int main() {
            std::filesystem::path p = \"/tmp\";
            return 0;
        }
    " HAS_FILESYSTEM)
    
    if(NOT HAS_FILESYSTEM)
        # May need to link stdc++fs on older compilers
        target_link_libraries(todo_notes_app PRIVATE stdc++fs)
    endif()
endif()

# Compiler warnings
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
    target_compile_options(todo_notes_app PRIVATE -Wall -Wextra -pedantic)
elseif(MSVC)
    target_compile_options(todo_notes_app PRIVATE /W4)
endif()

# Installation rules
install(TARGETS todo_notes_app DESTINATION bin)
