import pandas as pd
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv("output.csv")

# Get unique categories
categories = df["Category"].unique()

# -------------------------------
# Graph 1: Tracking Density vs Load Time (Colored by Category)
# -------------------------------
plt.figure()

for cat in categories:
    subset = df[df["Category"] == cat]
    plt.scatter(subset["Tracking Density"], subset["Load Time"], label=cat)

plt.xlabel("Tracking Density")
plt.ylabel("Load Time (s)")
plt.title("Tracking Density vs Load Time (by Category)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()


# -------------------------------
# Graph 2: Tracking Density vs Data Ratio (Colored)
# -------------------------------
plt.figure()

for cat in categories:
    subset = df[df["Category"] == cat]
    plt.scatter(subset["Tracking Density"], subset["Data Ratio"], label=cat)

plt.xlabel("Tracking Density")
plt.ylabel("Third-Party Data Ratio")
plt.title("Tracking Density vs Data Ratio (by Category)")
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()


# -------------------------------
# Graph 3: Category-wise Avg Tracking Density
# -------------------------------
category_density = df.groupby("Category")["Tracking Density"].mean()

plt.figure()
category_density.plot(kind="bar")

plt.xlabel("Category")
plt.ylabel("Average Tracking Density")
plt.title("Category-wise Tracking Density")
plt.xticks(rotation=45)
plt.grid()
plt.tight_layout()
plt.show()


# -------------------------------
# Graph 4: Category-wise Avg Load Time
# -------------------------------
category_load = df.groupby("Category")["Load Time"].mean()

plt.figure()
category_load.plot(kind="bar")

plt.xlabel("Category")
plt.ylabel("Average Load Time (s)")
plt.title("Category-wise Load Time")
plt.xticks(rotation=45)
plt.grid()
plt.tight_layout()
plt.show()


# -------------------------------
# Graph 5: Category-wise Avg Data Ratio
# -------------------------------
category_data = df.groupby("Category")["Data Ratio"].mean()

plt.figure()
category_data.plot(kind="bar")

plt.xlabel("Category")
plt.ylabel("Avg Third-Party Data Ratio")
plt.title("Category-wise Third-Party Data Usage")
plt.xticks(rotation=45)
plt.grid()
plt.tight_layout()
plt.show()


# -------------------------------
# Graph 6: Box Plot (Tracking Density Distribution)
# -------------------------------
plt.figure()
df.boxplot(column="Tracking Density", by="Category")

plt.title("Tracking Density Distribution by Category")
plt.suptitle("")  # removes default title
plt.xlabel("Category")
plt.ylabel("Tracking Density")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()