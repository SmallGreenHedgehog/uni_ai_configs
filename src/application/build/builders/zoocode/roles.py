from application.build.builders.interfaces.roles import RoleBuilder
from entities import Role
from utils.yaml.values import quote_value_if_needed


class ZooCodeRolesBuilder(RoleBuilder):
    def build(self, roles: list[Role]) -> None:
        lines = ["customModes:"]
        for role in roles:
            lines.extend(
                [
                    f"  - slug: {role.slug}",
                    f"    name: {role.name}",
                    f"    description: {quote_value_if_needed(role.description)}",
                    f"    roleDefinition: {quote_value_if_needed(role.role_definition)}",
                    f"    whenToUse: {quote_value_if_needed(role.when_to_use)}",
                    "    customInstructions: |-",
                ]
            )
            for instruction_line in role.custom_instructions.splitlines():
                if instruction_line:
                    lines.append(f"      {instruction_line}")
                else:
                    lines.append("")
            lines.append("    groups:")
            lines.extend(f"      - {group}" for group in role.groups)
            lines.append(f"    source: {role.source}")
        rendered = "\n".join(lines) + "\n"
        (self._root_dir / ".roomodes").write_text(rendered, encoding="utf-8")
