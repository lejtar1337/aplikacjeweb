import { ref } from "../vendor/vue.esm-browser.js";
import * as api from "./api.js";

export default {
  emits: ["logged-in"],
  setup(props, { emit }) {
    const mode = ref("login");
    const name = ref("");
    const email = ref("");
    const password = ref("");
    const error = ref("");

    async function submit() {
      error.value = "";
      try {
        if (mode.value === "register") {
          await api.register({
            name: name.value,
            email: email.value,
            password: password.value,
          });
        }
        const user = await api.login({ email: email.value, password: password.value });
        emit("logged-in", user);
      } catch (e) {
        error.value = api.describeError(e);
      }
    }

    return { mode, name, email, password, error, submit };
  },
  template: `
    <main class="layout layout-single">
      <section class="panel">
        <h2>{{ mode === "register" ? "Rejestracja" : "Logowanie" }}</h2>
        <form class="task-form" @submit.prevent="submit">
          <template v-if="mode === 'register'">
            <label for="login-name">Imię i nazwisko</label>
            <input id="login-name" v-model="name" required>
          </template>
          <label for="login-email">E-mail</label>
          <input id="login-email" type="email" v-model="email" required>
          <label for="login-password">Hasło</label>
          <input id="login-password" type="password" v-model="password" required>
          <button type="submit">{{ mode === "register" ? "Zarejestruj" : "Zaloguj" }}</button>
        </form>
        <p v-if="error" class="message message-error">{{ error }}</p>
        <button v-if="mode === 'login'" type="button" class="link-button" @click="mode = 'register'">
          Utwórz konto
        </button>
        <button v-else type="button" class="link-button" @click="mode = 'login'">
          Mam już konto
        </button>
      </section>
    </main>
  `,
};
