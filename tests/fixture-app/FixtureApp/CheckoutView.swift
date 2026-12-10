import SwiftUI
import Photos

// Test fixture for swiftui-hig. Every problem here is planted on purpose; see ../EXPECTED.md.

struct CheckoutView: View {
    @State private var promo = ""
    @State private var card = ""

    var body: some View {
        VStack(alignment: .leading, spacing: 13) {
            Text("Checkout")
                .font(.custom("Avenir-Heavy", size: 28))
            TextField("Card number", text: $card)
            TextField("Promo code", text: $promo)
            HStack {
                Image(systemName: "apple.logo")
                Text("Pay with Apple Pay")
                    .font(.system(size: 17, weight: .semibold))
            }
            .frame(width: 390, height: 44)
            .background(Color.black)
            .foregroundColor(.white)
            .cornerRadius(8)
            .onTapGesture { startPayment() }

            Button("Upload receipt photo") {
                PHPhotoLibrary.requestAuthorization(for: .readWrite) { _ in }
            }
            Button("Delete") { card = "" }
                .foregroundColor(.red)
        }
        .padding(15)
    }

    private func startPayment() {}
}
