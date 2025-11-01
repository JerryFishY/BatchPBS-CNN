# Define the name of the target (library) to be built
set(LIB_TARGET_NAME batchpbs-test)

# List of source files to be compiled into the target library
set(MODULE_FILES
    include/test_all.h 
    include/crypto_test.h
    include/homo_conv.h
    include/homo_relu.h
    src/crypto_test.cpp
    src/homo_conv.cpp
    src/homo_relu.cpp
    )

# Create a static library from the source files
add_library(${LIB_TARGET_NAME} STATIC ${MODULE_FILES})

# Specify the directories that the compiler will use to look for header files
target_include_directories(${LIB_TARGET_NAME} PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

# Set compilation flags for this target
set_target_properties(${LIB_TARGET_NAME} PROPERTIES COMPILE_FLAGS "${CMAKE_CXX_FLAGS}")

# Link the target with the batchpbs-crypto library
target_link_libraries(${LIB_TARGET_NAME} PRIVATE batchpbs-crypto)

# Define the name of the executable target to be built
set(EXE_TARGET_NAME test-all)

# Create an executable from the source file
enable_testing()
add_executable(${EXE_TARGET_NAME} src/test_all.cpp)

# Link the executable with the batchpbs-crypto and batchpbs-test libraries
target_link_libraries(${EXE_TARGET_NAME} PRIVATE batchpbs-crypto ${LIB_TARGET_NAME})