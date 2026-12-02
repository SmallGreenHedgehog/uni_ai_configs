from dataclasses import dataclass

from astroid import nodes
from pylint.checkers import BaseChecker
from pylint.lint import PyLinter


@dataclass
class _ClassRecord:
    base_names: list[str]
    methods: dict[str, nodes.FunctionDef]
    called_from_self: set[str]


class SubclassImplementationDependencyChecker(BaseChecker):
    name = "subclass-implementation-dependency"

    def __init__(self, linter: PyLinter) -> None:
        super().__init__(linter)
        self.msgs = {
            "W9001": (
                "Method %s is defined in the base class but invoked only from subclasses; "
                "move the invocation into the base class or declare the method abstract",
                "subclass-depends-on-base-implementation",
                "Emitted when a concrete base-class method is never called by its own class "
                "but is called from a subclass, so the subclass depends on base implementation details.",
            ),
        }
        self.__classes: dict[str, _ClassRecord] = {}
        self.__by_simple_name: dict[str, list[str]] = {}

    def open(self) -> None:
        self.__classes = {}
        self.__by_simple_name = {}

    # noinspection SpellCheckingInspection
    def visit_classdef(self, node: nodes.ClassDef) -> None:
        qualified_name = node.qname()
        record = self.__build_record(node)
        self.__classes[qualified_name] = record
        simple_name = qualified_name.rsplit(".", 1)[-1]
        self.__by_simple_name.setdefault(simple_name, []).append(qualified_name)

    def __build_record(self, node: nodes.ClassDef) -> _ClassRecord:
        methods: dict[str, nodes.FunctionDef] = {}
        for statement in node.body:
            if isinstance(statement, nodes.FunctionDef):
                methods[statement.name] = statement
        called_from_self = self.__collect_self_calls(list(methods.values()))
        record = _ClassRecord(
            base_names=list(node.basenames),
            methods=methods,
            called_from_self=called_from_self,
        )
        return record

    @staticmethod
    def __collect_self_calls(methods: list[nodes.FunctionDef]) -> set[str]:
        called: set[str] = set()
        for method in methods:
            calls = method.nodes_of_class(nodes.Call, skip_klass=(nodes.FunctionDef, nodes.Lambda))
            for call in calls:
                method_name = SubclassImplementationDependencyChecker.__called_method_name(call)
                if method_name is not None:
                    called.add(method_name)
        return called

    def close(self) -> None:
        subclass_calls = self.__build_subclass_calls()
        for qualified_name, record in self.__classes.items():
            for method_name, method_node in record.methods.items():
                is_violation = self.__is_violation(
                    record,
                    qualified_name,
                    method_name,
                    method_node,
                    subclass_calls,
                )
                if is_violation:
                    self.add_message(
                        "subclass-depends-on-base-implementation",
                        node=method_node,
                        args=(method_name,),
                    )

    def __build_subclass_calls(self) -> set[tuple[str, str]]:
        subclass_calls: set[tuple[str, str]] = set()
        for qualified_name, record in self.__classes.items():
            for called_name in record.called_from_self:
                defining_class = self.__defining_class(qualified_name, called_name)
                if defining_class is not None and defining_class != qualified_name:
                    subclass_calls.add((defining_class, called_name))
        return subclass_calls

    def __defining_class(self, qualified_name: str, method_name: str) -> str | None:
        current_name: str | None = qualified_name
        visited: set[str] = set()
        defining_class: str | None = None
        while current_name is not None and current_name not in visited and defining_class is None:
            visited.add(current_name)
            record = self.__classes[current_name]
            if method_name in record.methods:
                defining_class = current_name
            else:
                base_names = self.__resolved_bases(current_name)
                current_name = base_names[0] if base_names else None
        return defining_class

    def __resolved_bases(self, qualified_name: str) -> list[str]:
        record = self.__classes[qualified_name]
        resolved: list[str] = []
        for base_name in record.base_names:
            for base_qualified_name in self.__by_simple_name.get(base_name, []):
                if base_qualified_name != qualified_name:
                    resolved.append(base_qualified_name)
        return resolved

    @staticmethod
    def __is_violation(
        record: _ClassRecord,
        qualified_name: str,
        method_name: str,
        method_node: nodes.FunctionDef,
        subclass_calls: set[tuple[str, str]],
    ) -> bool:
        is_violation = False
        if not method_name.startswith("__"):
            has_special_decorator = SubclassImplementationDependencyChecker.__has_special_decorator(method_node)
            is_called_by_own_class = method_name in record.called_from_self
            is_called_from_subclass = (qualified_name, method_name) in subclass_calls
            is_violation = not has_special_decorator and not is_called_by_own_class and is_called_from_subclass
        return is_violation

    @staticmethod
    def __called_method_name(call: nodes.Call) -> str | None:
        method_name = None
        function = call.func
        if isinstance(function, nodes.Attribute):
            receiver = function.expr
            is_self_or_cls = isinstance(receiver, nodes.Name) and receiver.name in {"self", "cls"}
            is_super = SubclassImplementationDependencyChecker.__is_super_call(receiver)
            if is_self_or_cls or is_super:
                method_name = function.attrname
        return method_name

    @staticmethod
    def __is_super_call(receiver: nodes.NodeNG) -> bool:
        is_super_call = False
        if isinstance(receiver, nodes.Call) and isinstance(receiver.func, nodes.Name):
            is_super_call = receiver.func.name == "super"
        return is_super_call

    @staticmethod
    def __has_special_decorator(method: nodes.FunctionDef) -> bool:
        special_decorators = {"abstractmethod", "property", "cached_property"}
        decorator_names: set[str] = set()
        if method.decorators is not None:
            for decorator in method.decorators.nodes:
                decorator_name = SubclassImplementationDependencyChecker.__decorator_name(decorator)
                if decorator_name:
                    decorator_names.add(decorator_name)
        has_special_decorator = bool(decorator_names.intersection(special_decorators))
        return has_special_decorator

    @staticmethod
    def __decorator_name(decorator: nodes.NodeNG) -> str:
        name = ""
        if isinstance(decorator, nodes.Name):
            name = decorator.name
        elif isinstance(decorator, nodes.Attribute):
            name = decorator.attrname
        return name


def register(linter: PyLinter) -> None:
    linter.register_checker(SubclassImplementationDependencyChecker(linter))
