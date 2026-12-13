import assert from "node:assert/strict";
import { PrismaBetterSqlite3 } from "@prisma/adapter-better-sqlite3";
import { PrismaClient } from "./generated/prisma/client";

const db = new PrismaClient({
  adapter: new PrismaBetterSqlite3({ url: "file:./skill.db" }),
});

try {
  const email = "learner@example.test";
  const user = await db.user.upsert({
    where: { email },
    update: { posts: { deleteMany: {}, create: { title: "Verified" } } },
    create: { email, posts: { create: { title: "Verified" } } },
    select: { email: true, posts: { select: { title: true } } },
  });
  assert.deepEqual(user, { email, posts: [{ title: "Verified" }] });
  await assert.rejects(db.$transaction(async (tx) => {
    await tx.user.update({ where: { email }, data: { email: "rollback@example.test" } });
    throw new Error("intentional rollback");
  }), /intentional rollback/);
  assert.equal(await db.user.count({ where: { email } }), 1);
  assert.equal(await db.user.count({ where: { email: "rollback@example.test" } }), 0);
  console.log("nested write and rollback OK");
} finally {
  await db.$disconnect();
}
