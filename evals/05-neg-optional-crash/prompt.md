---
max_turns: 8
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
runs: 3
---
My Swift app crashes with "Fatal error: Unexpectedly found nil while unwrapping an Optional value" in this function. Fix it so it can't crash.

```swift
func loadProfile(id: String) async -> Profile {
    let url = URL(string: "https://api.example.com/profiles/\(id)")!
    let (data, _) = try! await URLSession.shared.data(from: url)
    return try! JSONDecoder().decode(Profile.self, from: data)
}
```
