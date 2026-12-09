"""The check: every number in an answer must appear in a result that a tool returned."""


# Task 2: numbers(text) returns the set of numbers written in a text, each as text, for example {"6", "234.5"}.
#   Take out "$" and ",", split into words, strip the characters ".:;()" from each end of a word,
#   and keep the word when it is a number: digits with at most one dot, so "KP-350" and "T0310" are not numbers.
def numbers(text):
    raise NotImplementedError("Task 2: write numbers")


# unverified(answer, results): the numbers of the answer that no tool result contains, as a sorted list.
# results is the list of strings the tools returned. A number the model calculated itself is unverified.
def unverified(answer, results):
    raise NotImplementedError("Task 2: write unverified")
