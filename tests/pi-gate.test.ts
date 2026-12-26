import { test } from "node:test";
import assert from "node:assert/strict";
import { refusal } from "../scripts/pi-gate.ts";

const gitPushReason = "Refused by gate: git push is not allowed in a delegated run";
const writeReason = "Refused by gate: write queries are not allowed in a delegated run";

test("refuses git push", () => {
  assert.equal(refusal("git push"), gitPushReason);
});

test("refuses git push origin main", () => {
  assert.equal(refusal("git push origin main"), gitPushReason);
});

test("refuses git -C path push", () => {
  assert.equal(refusal("git -C /tmp/repo push"), gitPushReason);
});

test("refuses git -c name=value push --force", () => {
  assert.equal(refusal("git -c user.name=x push --force"), gitPushReason);
});

test("refuses git push after cd &&", () => {
  assert.equal(refusal("cd repo && git push"), gitPushReason);
});

test("refuses psql update", () => {
  assert.equal(refusal('psql "$DATABASE_URL" -c "update t set a = 1"'), writeReason);
});

test("refuses psql DELETE in any letter case", () => {
  assert.equal(refusal("psql -c 'DELETE FROM t'"), writeReason);
});

test("refuses psql insert in a here-document", () => {
  assert.equal(refusal('psql "$DB" <<SQL\ninsert into t values (1);\nSQL'), writeReason);
});

test("refuses psql drop", () => {
  assert.equal(refusal('psql -c "drop table t"'), writeReason);
});

test("refuses psql truncate", () => {
  assert.equal(refusal('psql -c "truncate t"'), writeReason);
});

test("refuses psql alter", () => {
  assert.equal(refusal('psql -c "alter table t add column b int"'), writeReason);
});

test("allows git status", () => {
  assert.equal(refusal("git status"), undefined);
});

test("allows git stash push", () => {
  assert.equal(refusal("git stash push -m wip"), undefined);
});

test("allows git log --grep=push", () => {
  assert.equal(refusal("git log --grep=push"), undefined);
});

test("allows git commit mentioning push", () => {
  assert.equal(refusal('git commit -m "push later"'), undefined);
});

test("allows psql select of updated_at and deleted_at", () => {
  assert.equal(refusal('psql "$DATABASE_URL" -c "select updated_at, deleted_at from t"'), undefined);
});

test("allows npm test", () => {
  assert.equal(refusal("npm test"), undefined);
});

test("allows echo update", () => {
  assert.equal(refusal("echo update"), undefined);
});