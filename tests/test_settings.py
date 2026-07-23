TEST_PROGRAM = """
struct Person {
    name string
    age int = 42
}

function add(a int, b int) int {
    return a + b
}

function generic_add<T>(a T, b T) T {
    generic_add<Person>(Person{name: "John", age: 30}, Person{name: "Jane", age: 25})
    return a + b
}

function generic_print<T>(a T) {
}

function generic_multiply<T>(a T, b T) T {
    generic_print<int>(2)
    return a * b
}

function main() {
    var person Person = Person{name: "John", age: 30}
    var a int = 5
    var b int = 10
    var c int = 15
    var d int = 20

    while (a < b) {
        a = a + 1
    }

    a = c + d
    a = if a > b {
        << c
    } else {
        << d
    }

    var e int = add(a, d)
    var f int = generic_add<int>(c, d)
    var g string = generic_add<string>("hello", "world")
    var h int = generic_multiply<int>(c, d)
}
"""
