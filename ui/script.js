document.addEventListener("DOMContentLoaded", function() {
  async function getFiles() {
    try {
      const response = await fetch('http://127.0.0.1:8000/files');
      
      // Check if the request was successful (status 200-299)
      if (!response.ok) {
        throw new Error(`HTTP error! Status: ${response.status}`);
      }

      const data = await response.json(); // Parse response body as JSON
      return data;

    } catch (error) {
      console.error('Fetch error:', error);
    }
  }


  // render images and pdf
  (async () => {
    const files = await getFiles();

    const imageContainer = document.getElementById("images")
    const imagesExtensions = new Set(["jpg", "png", "jpeg"])

    for (let f of files.data) {
      const file_ext = f.path.split(".")[1]

      console.log("file path xxxxxxxxx", f.path)

        if (imagesExtensions.has(file_ext)) {
            const img = document.createElement("img")
            img.src = f.path
            img.width = 500

            imageContainer.appendChild(img)
        }
    }

  })();

})