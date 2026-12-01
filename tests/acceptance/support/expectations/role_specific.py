from entities import Rule


def build_merged_rules(
    general_rules: list[Rule],
    role_specific_rules: dict[str, list[Rule]],
) -> list[Rule]:
    merged: dict[str, Rule] = {rule.filename: rule for rule in general_rules}
    for rules in role_specific_rules.values():
        for rule in rules:
            merged.setdefault(rule.filename, rule)
    result = sorted(merged.values(), key=lambda rule: rule.filename)
    return result


def render_agents_md(rules: list[Rule]) -> str:
    content = "\n\n".join(rule.content.rstrip() for rule in rules) + "\n"
    return content


def extract_rule_filenames(rules: list[Rule]) -> list[str]:
    filenames = [rule.filename for rule in rules]
    return filenames


def extract_role_specific_filenames(role_specific_rules: dict[str, list[Rule]]) -> dict[str, list[str]]:
    filenames_by_slug = {
        slug: extract_rule_filenames(rules) for slug, rules in role_specific_rules.items()
    }
    return filenames_by_slug


def combine_role_specific_rules(role_specific_rules: dict[str, list[Rule]]) -> list[Rule]:
    rules = [rule for rules_for_role in role_specific_rules.values() for rule in rules_for_role]
    return rules


def extract_rule_contents(rules: list[Rule]) -> list[str]:
    contents = [rule.content.rstrip() for rule in rules]
    return contents


def combine_role_specific_contents(role_specific_rules: dict[str, list[Rule]]) -> list[str]:
    contents = extract_rule_contents(combine_role_specific_rules(role_specific_rules))
    return contents


def find_missing_contents(text: str, contents: list[str]) -> list[str]:
    missing = [content for content in contents if content not in text]
    return missing


def find_present_contents(text: str, contents: list[str]) -> list[str]:
    present = [content for content in contents if content in text]
    return present


def find_missing_filenames(files: dict[str, str], rules: list[Rule]) -> list[str]:
    missing = [rule.filename for rule in rules if rule.filename not in files]
    return missing


def find_mismatched_filenames(files: dict[str, str], rules: list[Rule]) -> list[str]:
    mismatched = [rule.filename for rule in rules if files.get(rule.filename) != rule.content]
    return mismatched


def find_rule_by_filename(rules: list[Rule], filename: str) -> Rule | None:
    found = next((rule for rule in rules if rule.filename == filename), None)
    return found


def find_role_specific_rules_with_filename(
    role_specific_rules: dict[str, list[Rule]],
    filename: str,
) -> list[Rule]:
    rules = [
        rule
        for rules_for_role in role_specific_rules.values()
        for rule in rules_for_role
        if rule.filename == filename
    ]
    return rules


def find_role_slugs_with_filename(
    role_specific_rules: dict[str, list[Rule]],
    filename: str,
) -> list[str]:
    slugs = [
        slug
        for slug, rules_for_role in role_specific_rules.items()
        if any(rule.filename == filename for rule in rules_for_role)
    ]
    return slugs


def find_roles_without_role_specific_rules(
    role_slugs: list[str],
    role_specific_rules: dict[str, list[Rule]],
) -> list[str]:
    slugs = [slug for slug in role_slugs if not role_specific_rules.get(slug)]
    return slugs


def find_unique_role_specific_rule_filenames(
    general_rules: list[Rule],
    role_specific_rules: dict[str, list[Rule]],
) -> list[str]:
    general_filenames = set(extract_rule_filenames(general_rules))
    role_filenames = extract_rule_filenames(combine_role_specific_rules(role_specific_rules))
    unique_filenames = [
        filename
        for filename in role_filenames
        if filename not in general_filenames and role_filenames.count(filename) == 1
    ]
    return unique_filenames
