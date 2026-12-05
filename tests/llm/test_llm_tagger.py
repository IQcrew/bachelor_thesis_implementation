import json
import unittest

from tsel import registry
from tsel import types as t
from tsel.modules.llm.llm_tagger import LlmTagger
from tsel.ports.llm import LlmError

from .fake_client import ScriptedClient

TAGS = t.TagSet([t.Tag("timer", "timers and PWM"), t.Tag("uart", "serial communication"),
                 t.Tag("memory", "buffers and allocation")])
DIFF = t.Diff("x", "y", [t.FileDiff("drv/uart.c", "modified",
                                    patch="@@ -1 +1 @@\n-int baud = 9600;\n+int baud = 115200;\n")])
TEST = t.TestCase("test/a.c::test_send", "test_send", "test/a.c")
SOURCE = "void test_send(void) { uart_send(1); }\n"


def change(tags, flag=False, slight=()):
    return json.dumps({"main": tags, "slight": list(slight), "no_functional_change": flag})


def test_answer(tags, suggested=(), slight=()):
    return json.dumps({"main": tags, "slight": list(slight), "suggested_tags": list(suggested)})


def tagger(*answers, **kw):
    client = ScriptedClient(*answers)
    return LlmTagger(client, **kw), client


class ChangeTest(unittest.TestCase):
    def test_one_call_per_change_set(self):
        two_files = t.Diff("x", "y", DIFF.files + [t.FileDiff("drv/t.c", "added", patch="+int t;\n")])
        made, client = tagger(change(["uart"]))
        self.assertEqual(made.tag_change(two_files, TAGS), t.ChangeTags(["uart"], False))
        self.assertEqual(len(client.prompts), 1)
        for expected in ("drv/uart.c", "drv/t.c", "+int baud = 115200;", "timer: timers and PWM"):
            self.assertIn(expected, client.prompts[0])

    def test_no_functional_change_flag(self):
        made, _ = tagger(change([], True))
        self.assertEqual(made.tag_change(DIFF, TAGS), t.ChangeTags([], True))

    def test_empty_diff_needs_no_model(self):
        made, client = tagger()
        self.assertEqual(made.tag_change(t.Diff("x", "y"), TAGS), t.ChangeTags([], True))
        self.assertEqual(client.prompts, [])

    def test_text_around_the_json_is_ignored(self):
        answer = "<think>{not this}</think>\nHere it is:\n```json\n" + change(["timer"]) + "\n```\nDone."
        made, client = tagger(answer)
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["timer"])
        self.assertEqual(len(client.prompts), 1)

    def test_names_are_matched_without_case_and_repeats(self):
        made, client = tagger(change([" UART ", "timer", "uart"]))
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["timer", "uart"])   # order of the set
        self.assertEqual(len(client.prompts), 1)

    def test_slight_tags_are_told_apart(self):
        made, _ = tagger(change(["uart"], slight=["memory", "uart"]))
        found = made.tag_change(DIFF, TAGS)
        self.assertEqual((found.tags, found.slight), (["uart", "memory"], ["memory"]))   # in both: main

    def test_a_test_has_strengths_too(self):
        made, _ = tagger(test_answer([], slight=["timer"]))
        found = made.tag_test(TEST, SOURCE, TAGS)
        self.assertEqual((found.tags, found.slight), (["timer"], ["timer"]))

    def test_invented_name_asks_again(self):
        made, client = tagger(change(["uart", "serial_port"]), change(["uart"]))
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["uart"])
        self.assertEqual(len(client.prompts), 2)
        self.assertIn("serial_port", client.prompts[1])          # told what was wrong
        self.assertTrue(client.prompts[1].startswith(client.prompts[0]))

    def test_unknown_names_are_dropped_after_two_more_tries(self):
        made, client = tagger(*[change(["uart", "made_up"])] * 3)
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["uart"])
        self.assertEqual(len(client.prompts), 3)

    def test_unreadable_answer_asks_again(self):
        made, client = tagger("I think uart.", '{"main": "uart"}', change(["uart"]))
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["uart"])
        self.assertEqual(len(client.prompts), 3)

    def test_last_readable_answer_counts(self):
        made, _ = tagger(change(["uart", "made_up"]), "no", "no")
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["uart"])

    def test_never_readable_is_an_error(self):
        made, client = tagger("no", "[1]", '{"main": [1], "no_functional_change": false}')
        with self.assertRaises(LlmError):
            made.tag_change(DIFF, TAGS)
        self.assertEqual(len(client.prompts), 3)

    def test_a_missing_flag_is_unreadable(self):
        made, client = tagger('{"main": []}', change([], True))
        made.tag_change(DIFF, TAGS)
        self.assertEqual(len(client.prompts), 2)

    def test_large_diff_is_cut_but_shows_every_file(self):
        files = [t.FileDiff(f"f{i}.c", "modified", patch=f"+start{i}\n" + "+x\n" * 5000) for i in range(3)]
        made, client = tagger(change(["uart"], True), max_chars=3000)
        found = made.tag_change(t.Diff("x", "y", files), TAGS)
        self.assertLess(len(client.prompts[0]), 6000)
        for i in range(3):
            self.assertIn(f"start{i}", client.prompts[0])
        self.assertFalse(found.no_functional_change)     # not all was seen, so it cannot be claimed

    def test_very_many_files_still_fit(self):
        files = [t.FileDiff(f"dir/file{i}.c", "modified", patch="+x\n" * 100) for i in range(2000)]
        made, client = tagger(change([], True), max_chars=3000)
        made.tag_change(t.Diff("x", "y", files), TAGS)
        self.assertLess(len(client.prompts[0]), 6000)

    def test_client_error_is_passed_on(self):
        class Broken(ScriptedClient):
            def complete(self, prompt):
                raise LlmError("server not running")

        with self.assertRaisesRegex(LlmError, "not running"):
            LlmTagger(Broken()).tag_change(DIFF, TAGS)


class TestTaggingTest(unittest.TestCase):
    def test_tags_of_a_test(self):
        made, client = tagger(test_answer(["uart"]))
        self.assertEqual(made.tag_test(TEST, SOURCE, TAGS), t.TestTags(["uart"]))
        for expected in ("test_send", "test/a.c", "uart_send(1);"):
            self.assertIn(expected, client.prompts[0])

    def test_suggested_tag_is_kept_apart(self):
        suggestion = {"name": "LIN bus", "description": "LIN\nserial bus"}
        made, client = tagger(test_answer(["uart"], [suggestion]))
        found = made.tag_test(TEST, SOURCE, TAGS)
        self.assertEqual(found.tags, ["uart"])
        self.assertEqual(found.suggested, [t.Tag("lin_bus", "LIN serial bus")])
        self.assertEqual(len(client.prompts), 1)             # a suggestion is not an invented tag

    def test_unusable_suggestions_are_dropped(self):
        suggested = [{"name": "uart", "description": "exists"}, {"name": "", "description": "x"},
                     "text", {"description": "no name"}, {"name": "spi"}, {"name": "SPI", "description": "again"}]
        made, _ = tagger(test_answer([], suggested))
        self.assertEqual(made.tag_test(TEST, SOURCE, TAGS).suggested, [t.Tag("spi", "")])

    def test_suggestions_may_be_left_out(self):
        made, _ = tagger('{"main": []}')
        self.assertEqual(made.tag_test(TEST, SOURCE, TAGS), t.TestTags())

    def test_invented_tags_are_checked_like_for_changes(self):
        made, client = tagger(*[test_answer(["uart", "made_up"])] * 3)
        self.assertEqual(made.tag_test(TEST, SOURCE, TAGS), t.TestTags(["uart"]))
        self.assertEqual(len(client.prompts), 3)

    def test_long_file_is_cut_around_the_test(self):
        source = "int a;\n" * 3000 + SOURCE + "int b;\n" * 3000
        made, client = tagger(test_answer([]), max_chars=2000)
        made.tag_test(TEST, source, TAGS)
        self.assertIn("uart_send(1);", client.prompts[0])
        self.assertLess(len(client.prompts[0]), 5000)

    def test_longer_name_is_not_taken_for_the_test(self):
        source = "void test_send_all(void) { }\n" + "int a;\n" * 3000 + SOURCE
        made, client = tagger(test_answer([]), max_chars=2000)
        made.tag_test(TEST, source, TAGS)
        self.assertIn("uart_send(1);", client.prompts[0])


FILE = '''#include "motor.h"
static int s_m;

static void setup(void) { motor_init(&s_m); }
static void arm(void) { setup(); }
static void unused_helper(void) { adc_read(); }

static void test_other(void)
{
    uart_send(1);   /* { not a brace that counts */
}

static void test_trips(void)
{
    arm();
    motor_current("}", 30000);
}

int main(void) { RUN(test_other); RUN(test_trips); }
'''
TRIPS = t.TestCase("test/a.c::test_trips", "test_trips", "test/a.c")


MANY = t.TagSet([t.Tag(f"tag{i:02}", "x") for i in range(30)])
COPY = [f"tag{i:02}" for i in range(3, 20)]         # a long unbroken stretch of the set


class SecondLookTest(unittest.TestCase):
    """Answers that look wrong are asked about once; what comes then counts."""

    def test_a_copy_of_the_list_is_questioned(self):
        made, client = tagger(change(COPY), change(["tag04"]))
        self.assertEqual(made.tag_change(DIFF, MANY).tags, ["tag04"])
        self.assertIn("unbroken stretch", client.prompts[1])

    def test_it_is_not_cut_if_the_model_insists(self):
        made, client = tagger(test_answer(COPY), test_answer(COPY))
        self.assertEqual(made.tag_test(TEST, SOURCE, MANY).tags, COPY)
        self.assertEqual(len(client.prompts), 2)

    def test_many_tags_apart_from_each_other_are_fine(self):
        spread = [f"tag{i:02}" for i in range(0, 30, 2)]
        made, client = tagger(change(spread))
        self.assertEqual(made.tag_change(DIFF, MANY).tags, spread)
        self.assertEqual(len(client.prompts), 1)

    def test_a_functional_change_without_tags_is_questioned(self):
        made, client = tagger(change([]), change(["uart"]))
        self.assertEqual(made.tag_change(DIFF, TAGS).tags, ["uart"])
        self.assertIn("no tag", client.prompts[1])

    def test_no_tags_is_fine_for_no_functional_change(self):
        made, client = tagger(change([], True))
        made.tag_change(DIFF, TAGS)
        self.assertEqual(len(client.prompts), 1)


class TestCodeTest(unittest.TestCase):
    def shown(self, test, source):
        made, client = tagger(test_answer([]))
        made.tag_test(test, source, TAGS)
        return client.prompts[0]

    def test_only_the_test_and_what_it_calls_is_shown(self):
        prompt = self.shown(TRIPS, FILE)
        for expected in ("motor_current(", "static void arm(void)", "static void setup(void)"):
            self.assertIn(expected, prompt)
        for other in ("uart_send", "adc_read", "int main"):
            self.assertNotIn(other, prompt)

    def test_unity_set_up_belongs_to_every_test(self):
        source = "void setUp(void) { reset_pool(); }\n" + FILE
        self.assertIn("reset_pool", self.shown(TRIPS, source))

    def test_a_test_that_is_not_found_gets_the_whole_file(self):
        other = t.TestCase("test/a.c::test_macro", "test_macro", "test/a.c")
        self.assertIn("uart_send", self.shown(other, FILE))


def one_file(patch, status="modified"):
    return t.Diff("x", "y", [t.FileDiff("drv/uart.c", status, patch=patch)])


class CommentTest(unittest.TestCase):
    def test_comment_lines_are_not_shown(self):
        made, client = tagger(change(["uart"]))
        made.tag_change(one_file("@@ -1 +1 @@\n-// the old note\n-send(1);\n+send(2);\n"), TAGS)
        self.assertNotIn("the old note", client.prompts[0])
        self.assertIn("+send(2);", client.prompts[0])

    def test_only_comments_need_no_model(self):
        made, client = tagger()
        diff = one_file("@@ -1 +1 @@\n-/* old */\n+/* new */\n")
        self.assertEqual(made.tag_change(diff, TAGS), t.ChangeTags([], True))
        self.assertEqual(made.classify_change(diff), t.ChangeLabels(["comment_or_format_only"], "no"))
        self.assertEqual(client.prompts, [])


GROUPED = t.TagSet([t.Tag("timer", "timers", "hardware"), t.Tag("uart", "serial", "hardware"),
                    t.Tag("memory", "buffers", "core")])


class TwoStepTest(unittest.TestCase):
    """A tag set with groups: first the areas, then the tags of those only."""

    def test_only_the_tags_of_the_chosen_areas_are_offered(self):
        made, client = tagger('{"areas": ["hardware"]}', change(["uart"]), change([]))
        self.assertEqual(made.tag_change(DIFF, GROUPED).tags, ["uart"])
        for expected in ("- hardware: timer, uart", "- core: memory", "+int baud = 115200;"):
            self.assertIn(expected, client.prompts[0])
        self.assertNotIn("- memory:", client.prompts[1])
        self.assertIn("- uart: serial", client.prompts[1])

    def test_a_test_goes_the_same_way(self):
        made, client = tagger('{"areas": ["core"]}', test_answer(["memory"], [{"name": "uart"}]))
        found = made.tag_test(TEST, SOURCE, GROUPED)
        self.assertEqual((found.tags, found.suggested), (["memory"], []))     # uart exists
        self.assertNotIn("- uart:", client.prompts[1])

    def test_without_a_usable_area_all_tags_are_offered(self):
        made, client = tagger('{"areas": ["nowhere"]}', change(["memory"]))
        self.assertEqual(made.tag_change(DIFF, GROUPED).tags, ["memory"])
        self.assertIn("- uart: serial", client.prompts[1])


class ClassifyTest(unittest.TestCase):
    def test_labels_from_the_closed_list(self):
        made, client = tagger('{"kinds": ["constant_or_config", "made_up"], "behaviour": "yes"}')
        self.assertEqual(made.classify_change(DIFF), t.ChangeLabels(["constant_or_config"], "yes"))
        for expected in ("logic_fix", "unsure", "+int baud = 115200;"):
            self.assertIn(expected, client.prompts[0])

    def test_asks_again_and_then_gives_up(self):
        made, client = tagger("no", '{"kinds": ["nothing"], "behaviour": "yes"}', "no")
        with self.assertRaises(LlmError):
            made.classify_change(DIFF)
        self.assertEqual(len(client.prompts), 3)


class RegistryTest(unittest.TestCase):
    def test_built_with_a_given_client(self):
        client = ScriptedClient(change([], True))
        made = registry.create("tagger", "llm_tagger", client)
        self.assertEqual((made.name, made.version), ("llm_tagger", "8"))
        made.tag_change(DIFF, TAGS)
        self.assertEqual(len(client.prompts), 1)


class CosmeticChangeTest(unittest.TestCase):
    def test_only_parentheses_changed_is_not_asked_about(self):
        diff = t.Diff("x", "y", [t.FileDiff("drv/a.c", "modified",
                                            patch="@@ -1 +1 @@\n-return 1;\n+return (1);\n")])
        made, client = tagger()
        self.assertEqual(made.tag_change(diff, TAGS), t.ChangeTags([], True))
        self.assertEqual(client.prompts, [])

    def test_cosmetic_file_is_left_out_of_the_question(self):
        cosmetic = t.FileDiff("drv/a.c", "modified", patch="@@ -1 +1 @@\n-return 1;\n+return (1);\n")
        made, client = tagger(change(["uart"]))
        made.tag_change(t.Diff("x", "y", [cosmetic] + DIFF.files), TAGS)
        self.assertNotIn("drv/a.c", client.prompts[0])
        self.assertIn("+int baud = 115200;", client.prompts[0])


class ImpactTest(unittest.TestCase):
    def test_users_are_listed_in_both_questions(self):
        groups = t.TagSet([t.Tag("timer", "timers", group="drivers"), t.Tag("uart", "serial", group="drivers"),
                           t.Tag("math", "math", group="lib")])
        made, client = tagger(json.dumps({"areas": ["lib", "drivers"]}), change(["math"], slight=["uart"]), change([]))
        made.tag_change(DIFF, groups, ["q15_sqrt (src/math.c) is used by: svm_limit (src/svm.c)"])
        for prompt in client.prompts[:2]:
            self.assertIn("q15_sqrt (src/math.c) is used by: svm_limit (src/svm.c)", prompt)

    def test_no_users_no_block(self):
        made, client = tagger(change(["uart"]))
        made.tag_change(DIFF, TAGS)
        self.assertNotIn("the functions that use them", client.prompts[0])


class SiblingTest(unittest.TestCase):
    TAGS = t.TagSet([t.Tag("send", "sending", group="uart"), t.Tag("receive", "receiving", group="uart"),
                     t.Tag("period", "timer period", group="timer")])

    def test_further_tags_of_the_same_group_are_slight(self):
        made, client = tagger(json.dumps({"areas": ["uart"]}), change(["send"]), change([], slight=["receive"]))
        found = made.tag_change(DIFF, self.TAGS)
        self.assertEqual((found.tags, found.slight), (["send", "receive"], ["receive"]))
        self.assertIn("receive: receiving", client.prompts[2])
        self.assertNotIn("period", client.prompts[2])

    def test_no_second_question_without_a_tag(self):
        made, client = tagger(json.dumps({"areas": ["uart"]}), change([], True))
        made.tag_change(DIFF, self.TAGS)
        self.assertEqual(len(client.prompts), 2)
