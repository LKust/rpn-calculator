import re
import unittest
from typing import List, Dict, Union

PRECEDENCE: Dict[str, int] = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3, "~": 4}
RIGHT_ASSOC: set = {"^", "~"}


class RPNCalculator:
    @staticmethod
    def tokenize(expression: str) -> List[str]:
        expression = expression.replace(" ", "")
        raw_tokens = re.findall(r"\d+\.\d+|\d+|[+*/^()-]", expression)

        tokens = []
        for i, token in enumerate(raw_tokens):
            if token == "---":
                if i == 0 or raw_tokens[i - 1] in ("(", "+", "-", "*", "/", "^"):
                    tokens.append("~")
                    continue
            tokens.append(token)

        return tokens

    # Преобр список токенов в обр польскую запись
    # Алгоритм сортировочной станции
    @classmethod
    def to_rpn(cls, tokens: List[str]) -> List[str]:
        output_queue: List[str] = []
        operator_stack: List[str] = []

        for token in tokens:
            if re.match(r"^\d+(\.\d+)?$", token):
                output_queue.append(token)

            elif token == "(":
                operator_stack.append(token)

            elif token == ")":
                while operator_stack and operator_stack[-1] != "(":
                    output_queue.append(operator_stack.pop())
                if not operator_stack:
                    raise ValueError("Нарушен баланс скобок")
                operator_stack.pop()

            else:
                while operator_stack and operator_stack[-1] != "(":
                    top_op = operator_stack[-1]
                    if (
                        token not in RIGHT_ASSOC
                        and PRECEDENCE[token] <= PRECEDENCE[top_op]
                    ) or (
                        token in RIGHT_ASSOC and PRECEDENCE[token] < PRECEDENCE[top_op]
                    ):
                        output_queue.append(operator_stack.pop())
                    else:
                        break
                operator_stack.append(token)

        while operator_stack:
            op = operator_stack.pop()
            if op == "(":
                raise ValueError("Нарушен баланс скобок")
            output_queue.append(op)

        return output_queue

    @staticmethod
    def evaluate(rpn: List[str]) -> float:
        stack: List[float] = []

        for token in rpn:
            if re.match(r"^\d+(\.\d+)?$", token):
                stack.append(float(token))
            elif token == "~":
                if len(stack) < 1:
                    raise ValueError("Недостаточно операндов для унарного минуса")
                a = stack.pop()
                stack.append(-a)
            else:
                if len(stack) < 2:
                    raise ValueError("Недостаточно операндов для операции")

                b = stack.pop()
                a = stack.pop()

                if token == "+":
                    result = a + b
                elif token == "-":
                    result = a - b
                elif token == "*":
                    result = a * b
                elif token == "/":
                    if b == 0:
                        raise ZeroDivisionError("Деление на ноль")
                    result = a / b
                elif token == "^":
                    result = a**b
                else:
                    raise ValueError(f"Неизвестный оператор: {token}")

                stack.append(result)

        if len(stack) != 1:
            raise ValueError("Некорректное выражение: слишком много операндов")

        return stack[0]

    @classmethod
    def calculate(cls, expression: str) -> Union[float, int]:
        tokens = cls.tokenize(expression)
        rpn = cls.to_rpn(tokens)
        result = cls.evaluate(rpn)

        return int(result) if result.is_integer() else result


# Тесты
class TestRPNCalculator(unittest.TestCase):
    def test_tokenize(self):
        self.assertEqual(RPNCalculator.tokenize("3 + 4"), ["3", "+", "4"])
        self.assertEqual(RPNCalculator.tokenize("-5+3"), ["~", "5", "+", "3"])
        self.assertEqual(
            RPNCalculator.tokenize("2*(-3)"), ["2", "*", "(", "~", "3", ")"]
        )
        self.assertEqual(RPNCalculator.tokenize("3 * -2"), ["3", "*", "~", "2"])

    def test_to_rpn(self):
        self.assertEqual(RPNCalculator.to_rpn(["3", "+", "4"]), ["3", "4", "+"])
        self.assertEqual(
            RPNCalculator.to_rpn(["3", "+", "4", "*", "2"]), ["3", "4", "2", "*", "+"]
        )
        self.assertEqual(
            RPNCalculator.to_rpn(["(", "1", "-", "2", ")"]), ["1", "2", "-"]
        )
        self.assertEqual(
            RPNCalculator.to_rpn(["3", "*", "~", "2"]), ["3", "2", "~", "*"]
        )

    def test_evaluate(self):
        self.assertAlmostEqual(RPNCalculator.evaluate(["3", "4", "+"]), 7.0)
        self.assertAlmostEqual(RPNCalculator.evaluate(["5", "1", "2", "+", "-"]), 2.0)
        self.assertAlmostEqual(RPNCalculator.evaluate(["3", "2", "~", "*"]), -6.0)

        with self.assertRaises(ZeroDivisionError):
            RPNCalculator.evaluate(["5", "0", "/"])

    def test_calculate_integration(self):
        self.assertEqual(RPNCalculator.calculate("2 + 2"), 4)
        self.assertEqual(RPNCalculator.calculate("10 - 4 * 2"), 2)
        self.assertEqual(RPNCalculator.calculate("(10 - 4) * 2"), 12)

        self.assertAlmostEqual(RPNCalculator.calculate("10 / 4"), 2.5)
        self.assertEqual(RPNCalculator.calculate("2 ^ 3"), 8)

        self.assertEqual(RPNCalculator.calculate("-5 + 3"), -2)
        self.assertEqual(RPNCalculator.calculate("3 * -2"), -6)
        self.assertEqual(RPNCalculator.calculate("-(2 + 3)"), -5)
        self.assertEqual(RPNCalculator.calculate("2*(-3)"), -6)

        self.assertAlmostEqual(
            RPNCalculator.calculate("3 + 4 * 2 / ( 1 - 5 ) ^ 2"), 3.5
        )

    def test_invalid_expressions(self):
        with self.assertRaises(ValueError):
            RPNCalculator.calculate("3 + * 4")
        with self.assertRaises(ValueError):
            RPNCalculator.calculate("(3 + 4")


def inp():
    while True:
        expression = input("\nВведите выражение: ").strip()

        if expression.lower() in ("q"):
            break

        tokens = RPNCalculator.tokenize(expression)
        rpn = RPNCalculator.to_rpn(tokens)
        result = RPNCalculator.evaluate(rpn)

        print(f"  Токены:    {tokens}")
        print(f"  ОПЗ:       {rpn}")
        print(f"  Ответ: {result}")


if __name__ == "__main__":
    unittest.main(argv=["first-arg-is-ignored"], exit=False)
    inp()
