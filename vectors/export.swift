// Prints the vectors that macOS has for the words it reads: swift export.swift word|sentence < words
import Foundation
import NaturalLanguage

let words = CommandLine.arguments[1] == "word" ? NLEmbedding.wordEmbedding(for: .english)! : NLEmbedding.sentenceEmbedding(for: .english)!
while let word = readLine() {
    if let vector = words.vector(for: word) {
        print(word + "\t" + vector.map { String(format: "%.5f", $0) }.joined(separator: " "))
    }
}
