"""The test level of a failing test, for the summary of what was generated."""


def level_of(project: str, test: str, fault_file: str) -> str:
    path = test.split("::")[0]
    if project == "cjson":
        # cJSON_Utils is the only code that builds on cJSON, so its tests are the downstream ones
        utils_test = "utils" in path or "json_patch" in path
        return "downstream" if utils_test and fault_file in ("cJSON.c", "cJSON.h") else "unit"
    parts = path.split("/")
    return parts[1] if len(parts) > 2 else "unit"
