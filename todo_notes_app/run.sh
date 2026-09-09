#!/bin/bash

# Quick Start Script for Todo & Notes App

echo "📝 Todo & Notes App - Quick Start"
echo "================================="
echo ""

# Check if build directory exists
if [ ! -d "build" ]; then
    echo "Creating build directory..."
    mkdir -p build
    cd build
    cmake ..
    cd ..
fi

# Build the application
echo "Building application..."
cd build
cmake --build .
cd ..

# Run the application
echo ""
echo "Starting application..."
echo "Press Q to quit, H for help"
echo ""
./build/todo_notes_app
