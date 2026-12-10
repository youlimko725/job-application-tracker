import { expect, test } from "@playwright/test"
import { createUser } from "./utils/privateApi"
import {
  randomCompany,
  randomEmail,
  randomNotes,
  randomPassword,
  randomRole,
} from "./utils/random"
import { logInUser } from "./utils/user"

test("Applications page is accessible and shows correct title", async ({
  page,
}) => {
  await page.goto("/applications")
  await expect(page.getByRole("heading", { name: "Applications" })).toBeVisible()
  await expect(
    page.getByText("Create and manage your job applications"),
  ).toBeVisible()
})

test("Add Application button is visible", async ({ page }) => {
  await page.goto("/applications")
  await expect(
    page.getByRole("button", { name: "Add Application" }),
  ).toBeVisible()
})

test.describe("Applications management", () => {
  test.use({ storageState: { cookies: [], origins: [] } })
  let email: string
  const password = randomPassword()

  test.beforeAll(async () => {
    email = randomEmail()
    await createUser({ email, password })
  })

  test.beforeEach(async ({ page }) => {
    await logInUser(page, email, password)
    await page.goto("/applications")
  })

  test("Create a new application successfully", async ({ page }) => {
    const company = randomCompany()
    const role = randomRole()
    const notes = randomNotes()

    await page.getByRole("button", { name: "Add Application" }).click()
    await page.getByLabel("Company").fill(company)
    await page.getByLabel("Role").fill(role)
    await page.getByLabel("Notes").fill(notes)
    await page.getByRole("button", { name: "Save" }).click()

    await expect(page.getByText("Application created successfully")).toBeVisible()
    await expect(page.getByText(company)).toBeVisible()
  })

  test("Create application with only required fields", async ({ page }) => {
    const company = randomCompany()
    const role = randomRole()

    await page.getByRole("button", { name: "Add Application" }).click()
    await page.getByLabel("Company").fill(company)
    await page.getByLabel("Role").fill(role)
    await page.getByRole("button", { name: "Save" }).click()

    await expect(page.getByText("Application created successfully")).toBeVisible()
    await expect(page.getByText(company)).toBeVisible()
  })

  test("Cancel application creation", async ({ page }) => {
    await page.getByRole("button", { name: "Add Application" }).click()
    await page.getByLabel("Company").fill("Test Company")
    await page.getByRole("button", { name: "Cancel" }).click()

    await expect(page.getByRole("dialog")).not.toBeVisible()
  })

  test("Company is required", async ({ page }) => {
    await page.getByRole("button", { name: "Add Application" }).click()
    await page.getByLabel("Company").fill("")
    await page.getByLabel("Company").blur()

    await expect(page.getByText("Company is required")).toBeVisible()
  })

  test.describe("Edit and Delete", () => {
    let company: string

    test.beforeEach(async ({ page }) => {
      company = randomCompany()

      await page.getByRole("button", { name: "Add Application" }).click()
      await page.getByLabel("Company").fill(company)
      await page.getByLabel("Role").fill(randomRole())
      await page.getByRole("button", { name: "Save" }).click()
      await expect(page.getByText("Application created successfully")).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()
    })

    test("Edit an application successfully", async ({ page }) => {
      const applicationRow = page.getByRole("row").filter({ hasText: company })
      await applicationRow.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Application" }).click()

      const updatedCompany = randomCompany()
      await page.getByLabel("Company").fill(updatedCompany)
      await page.getByRole("button", { name: "Save" }).click()

      await expect(
        page.getByText("Application updated successfully"),
      ).toBeVisible()
      await expect(page.getByText(updatedCompany)).toBeVisible()
    })

    test("Delete an application successfully", async ({ page }) => {
      const applicationRow = page.getByRole("row").filter({ hasText: company })
      await applicationRow.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Delete Application" }).click()

      await page.getByRole("button", { name: "Delete" }).click()

      await expect(
        page.getByText("The application was deleted successfully"),
      ).toBeVisible()
      await expect(page.getByText(company)).not.toBeVisible()
    })
  })
})

test.describe("Applications empty state", () => {
  test.use({ storageState: { cookies: [], origins: [] } })

  test("Shows empty state message when no applications exist", async ({
    page,
  }) => {
    const email = randomEmail()
    const password = randomPassword()
    await createUser({ email, password })
    await logInUser(page, email, password)

    await page.goto("/applications")

    await expect(
      page.getByText("You don't have any applications yet"),
    ).toBeVisible()
    await expect(
      page.getByText("Add a new application to get started"),
    ).toBeVisible()
  })
})
