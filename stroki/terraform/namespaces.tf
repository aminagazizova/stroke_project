resource "kubernetes_namespace" "stroke" {
  metadata {
    name = "stroke"
  }
}